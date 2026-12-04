"""Local JSON API over the bot's sources and analysis: ``lego-scraper api``.

Vinted has no public JSON API anymore, so this is the API: the same data the
bot reads (the site's RSC flight), served as clean JSON on a local port.

    GET /                         endpoint list
    GET /health                   status and version
    GET /vinted/search?q=&page=   newest listings for a query
    GET /vinted/items/{id}        description, condition and seller of one listing
    GET /vinted/deals?q=&page=&enrich=10
                                  search + full analysis: deals with negotiation
                                  target and resale profit, and why the rest was rejected

Read-only: it never posts to Discord and never marks listings as seen, so it can
run next to the bot. Standard library only, no extra dependency.
"""

from __future__ import annotations

import asyncio
import contextlib
import dataclasses
import json
import logging
from enum import Enum
from typing import Any
from urllib.parse import parse_qs, urlsplit

from lego_scraper import __version__
from lego_scraper.analyzer import REASONS, Analyzer
from lego_scraper.catalog import LegoCatalog
from lego_scraper.config import AppConfig
from lego_scraper.deal import estimate_negotiation, estimate_profit, listing_age_days
from lego_scraper.models import Listing, Verdict
from lego_scraper.sources import RateLimited, SourceError
from lego_scraper.sources.vinted import VintedSource
from lego_scraper.store import Store

log = logging.getLogger("api")

MAX_ENRICH = 40


class HttpError(Exception):
    def __init__(self, status: int, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.headers = headers or {}


def to_json(value: Any) -> Any:
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        out = {f.name: to_json(getattr(value, f.name)) for f in dataclasses.fields(value)}
        if hasattr(value, "roi_target"):
            out["roi_target"] = value.roi_target
        return out
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, dict):
        return {str(k): to_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_json(v) for v in value]
    return value


def verdict_json(v: Verdict) -> dict:
    match = v.match
    return {
        "accepted": v.accepted,
        "reason": v.reason,
        "reason_label": REASONS.get(v.reason or "", v.reason),
        "detail": v.detail,
        "set": None if match is None else {
            "id": match.set.id, "name": match.set.name,
            "retail_price": match.set.retail_price, "ambiguous": match.ambiguous,
        },
        "reference_price": v.reference_price,
        "reference_label": v.reference_label,
        "discount_pct": v.discount,
        "market_median": v.market_median,
        "market_samples": v.market_samples,
        "negotiation": to_json(v.negotiation),
        "profit": to_json(v.profit),
        "listing": to_json(v.listing),
    }


class Api:
    def __init__(self, config: AppConfig, source: VintedSource, analyzer: Analyzer, store: Store):
        self.config = config
        self.source = source
        self.analyzer = analyzer
        self.store = store

    async def handle(self, path: str, query: dict[str, list[str]]) -> Any:
        def arg(name: str, default: str | None = None) -> str | None:
            return query.get(name, [default])[0]

        def int_arg(name: str, default: int, low: int, high: int) -> int:
            raw = arg(name, str(default))
            try:
                return max(low, min(high, int(raw)))
            except (TypeError, ValueError):
                raise HttpError(400, f"'{name}' must be an integer") from None

        parts = [p for p in path.split("/") if p]
        if not parts:
            return {"name": "lego-scraper api", "version": __version__, "endpoints": [
                "/health", "/vinted/search?q=lego+star+wars&page=1",
                "/vinted/items/{id}", "/vinted/deals?q=lego+star+wars&page=1&enrich=10",
            ]}
        if parts == ["health"]:
            return {"ok": True, "version": __version__}
        if parts[0] != "vinted":
            raise HttpError(404, "unknown endpoint, see /")

        if parts[1:] == ["search"]:
            q = arg("q") or "lego star wars"
            listings = await self.source.search(q, int_arg("page", 1, 1, 50))
            return {"query": q, "count": len(listings), "items": to_json(listings)}

        if len(parts) == 3 and parts[1] == "items":
            if not parts[2].isdigit():
                raise HttpError(400, "item id must be numeric")
            listing = Listing(platform="vinted", id=parts[2], title="", price=0.0,
                              url=f"{self.source.base_url}/items/{parts[2]}")
            listing = await self.source.enrich(listing)
            return {"id": listing.id, "url": listing.url, "description": listing.description,
                    "condition": listing.condition.value, "seller_name": listing.seller_name,
                    "seller_rating": listing.seller_rating,
                    "seller_reviews": listing.seller_reviews,
                    "seller_is_pro": listing.seller_is_pro}

        if parts[1:] == ["deals"]:
            q = arg("q") or "lego star wars"
            return await self.deals(q, int_arg("page", 1, 1, 50),
                                    int_arg("enrich", 10, 0, MAX_ENRICH))

        raise HttpError(404, "unknown endpoint, see /")

    async def deals(self, query: str, page: int, enrich: int) -> dict:
        listings = await self.source.search(query, page)
        verdicts: list[Verdict] = []
        pending: list[tuple[int, Verdict]] = []
        for listing in listings:
            v = self.analyzer.evaluate(listing)
            if v.needs_enrichment:
                pending.append((v.extra.get("priority", 1), v))
            else:
                verdicts.append(v)

        pending.sort(key=lambda pv: pv[0])
        for i, (_priority, v) in enumerate(pending):
            if i >= enrich:
                v.accepted, v.reason = False, "not_checked"
                v.detail = "raise ?enrich= to load more listing pages"
                verdicts.append(v)
                continue
            try:
                listing = await self.source.enrich(v.listing)
            except SourceError as e:
                v.accepted, v.reason, v.detail = False, "not_checked", str(e)
                verdicts.append(v)
                continue
            final = self.analyzer.evaluate(listing)
            if final.needs_enrichment:
                final.needs_enrichment, final.reason = False, final.reason or "no_set_id"
            verdicts.append(final)

        cfg = self.config.deal
        for v in verdicts:
            if not v.accepted:
                continue
            seen = self.store.get("vinted", v.listing.id)
            v.negotiation = estimate_negotiation(
                v, cfg, listing_age_days(v.listing, seen.first_seen if seen else None))
            v.profit = estimate_profit(v, v.negotiation, cfg)
            if (cfg.min_profit is not None and v.profit is not None
                    and v.profit.profit_target < cfg.min_profit):
                v.accepted, v.reason = False, "low_profit"
                v.detail = f"{v.profit.profit_target:+.0f} € (needs {cfg.min_profit:+.0f} €)"

        deals = sorted((v for v in verdicts if v.accepted),
                       key=lambda v: -(v.profit.profit_target if v.profit else 0))
        rejected: dict[str, int] = {}
        for v in verdicts:
            if not v.accepted:
                rejected[v.reason or "?"] = rejected.get(v.reason or "?", 0) + 1
        return {
            "query": query, "page": page, "analyzed": len(verdicts), "deals_count": len(deals),
            "deals": [verdict_json(v) for v in deals],
            "rejected": dict(sorted(rejected.items(), key=lambda kv: -kv[1])),
        }


_STATUS = {200: "OK", 400: "Bad Request", 404: "Not Found", 405: "Method Not Allowed",
           429: "Too Many Requests", 500: "Internal Server Error", 502: "Bad Gateway"}


async def _respond(writer: asyncio.StreamWriter, status: int, body: Any,
                   headers: dict[str, str] | None = None) -> None:
    data = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
    head = [f"HTTP/1.1 {status} {_STATUS.get(status, '')}",
            "Content-Type: application/json; charset=utf-8",
            f"Content-Length: {len(data)}", "Connection: close"]
    head += [f"{k}: {v}" for k, v in (headers or {}).items()]
    writer.write(("\r\n".join(head) + "\r\n\r\n").encode("latin-1") + data)
    with contextlib.suppress(ConnectionError):
        await writer.drain()


def make_handler(api: Api):
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request_line = await asyncio.wait_for(reader.readline(), timeout=10)
            end_of_headers = (b"\r\n", b"\n", b"")
            while (await asyncio.wait_for(reader.readline(), timeout=10)) not in end_of_headers:
                pass  # headers are not needed
            try:
                method, target, _ = request_line.decode("latin-1").split(" ", 2)
            except ValueError:
                return await _respond(writer, 400, {"error": "malformed request"})
            if method != "GET":
                return await _respond(writer, 405, {"error": "only GET is supported"})
            url = urlsplit(target)
            try:
                body = await api.handle(url.path, parse_qs(url.query))
                await _respond(writer, 200, body)
            except HttpError as e:
                await _respond(writer, e.status, {"error": str(e)}, e.headers)
            except RateLimited as e:
                await _respond(writer, 429, {"error": "Vinted rate limit"},
                               {"Retry-After": f"{e.retry_after:.0f}"})
            except SourceError as e:
                await _respond(writer, 502, {"error": str(e)})
            except Exception:
                log.exception("Unhandled error on %s", target)
                await _respond(writer, 500, {"error": "internal error"})
        except (TimeoutError, ConnectionError):
            pass
        finally:
            writer.close()
            with contextlib.suppress(Exception):
                await writer.wait_closed()

    return handle


async def serve(config: AppConfig, host: str, port: int) -> int:
    catalog = LegoCatalog.load(config.resolve(config.paths.catalog))
    store = Store(config.resolve(config.paths.database))
    source = VintedSource(domain=config.platforms.vinted.domain)
    await source.start()
    api = Api(config, source, Analyzer(catalog, config, store), store)
    server = await asyncio.start_server(make_handler(api), host, port)
    log.info("Lego Scraper API %s listening on http://%s:%d", __version__, host, port)
    try:
        async with server:
            await server.serve_forever()
    finally:
        await source.close()
        store.close()
    return 0
