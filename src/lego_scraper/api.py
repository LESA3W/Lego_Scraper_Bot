"""Deals website and local JSON API.

Runs inside ``lego-scraper run`` (see the ``web`` config section) or on its own
with ``lego-scraper api``. Vinted has no public JSON API anymore, so this is the
API: the same data the bot reads (the site's RSC flight), served as clean JSON.

    GET /                         the deals website
    GET /reglages                 the settings page
    GET /api                      endpoint list
    GET /api/deals?after=&limit=  deals posted by the bot, newest first, plus 24 h stats
    POST /api/deals/{id}/seen|unseen|hide|unhide
    GET|POST /api/config          read or save config.yaml (the bot then restarts)
    GET /health                   status and version
    GET /vinted/search?q=&page=   newest listings for a query
    GET /vinted/items/{id}        description, condition and seller of one listing
    GET /vinted/deals?q=&page=&enrich=10
                                  search + full analysis: deals with negotiation
                                  target and resale profit, and why the rest was rejected

The /vinted endpoints are read-only: they never post anything and never mark
listings as seen. Standard library only, no extra dependency.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import time
from collections.abc import Callable
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx

from lego_scraper import __version__
from lego_scraper.analyzer import Analyzer
from lego_scraper.catalog import LegoCatalog
from lego_scraper.config import AppConfig, ConfigError, save_config
from lego_scraper.deal import estimate_negotiation, estimate_profit, listing_age_days
from lego_scraper.filters import BANNED_IN_TITLE, BANNED_PHRASES
from lego_scraper.models import Listing, Verdict
from lego_scraper.refresh import USER_AGENT
from lego_scraper.sell import sale_info
from lego_scraper.serialize import to_json, verdict_json
from lego_scraper.shop import ShopPrices
from lego_scraper.sources import RateLimited, SourceError
from lego_scraper.sources.vinted import VintedSource
from lego_scraper.store import Store
from lego_scraper.web import DEALS_PAGE, SETTINGS_PAGE

log = logging.getLogger("api")

MAX_ENRICH = 40
STARTED = time.time()  # lets the settings page see that the bot restarted


class HttpError(Exception):
    def __init__(self, status: int, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.headers = headers or {}


PHOTO_PREFIX = "https://www.avenuedelabrique.com/img/produits/"


class Binary(bytes):
    """A raw response body, e.g. an image."""

    content_type = "application/octet-stream"


class Jpeg(Binary):
    content_type = "image/jpeg"


class Html(str):
    """A response body that is a web page, not JSON."""


class Api:
    def __init__(self, config: AppConfig, source: VintedSource | None, analyzer: Analyzer,
                 store: Store, on_config_saved: Callable[[], None] | None = None,
                 leboncoin=None):
        self.config = config
        self.source = source
        self.analyzer = analyzer
        self.store = store
        self.on_config_saved = on_config_saved  # e.g. restart the bot with the new settings
        self.leboncoin = leboncoin  # its browser, to solve a CAPTCHA from the site
        self.shop = ShopPrices(store)

    async def handle_post_async(self, path: str, body: Any) -> Any:
        if [p for p in path.split("/") if p] == ["api", "captcha", "input"]:
            if self.leboncoin is None:
                raise HttpError(404, "LeBonCoin is not running")
            events = body.get("events") if isinstance(body, dict) else None
            if not isinstance(events, list) or not events:
                raise HttpError(400, "expected {\"events\": [...]}")
            try:
                pending = await self.leboncoin.human_input(events)
            except (KeyError, TypeError, ValueError):
                raise HttpError(400, "malformed events") from None
            return {"ok": True, "pending": pending}
        return self.handle_post(path, body)

    def handle_post(self, path: str, body: Any) -> Any:
        parts = [p for p in path.split("/") if p]
        flags = {"seen": {"seen": True}, "unseen": {"seen": False},
                 "hide": {"hidden": True}, "unhide": {"hidden": False},
                 "fav": {"fav": True}, "unfav": {"fav": False}}
        if len(parts) == 4 and parts[:2] == ["api", "deals"] and parts[3] == "note":
            if not parts[2].isdigit():
                raise HttpError(400, "deal id must be numeric")
            note = body.get("note") if isinstance(body, dict) else None
            if not isinstance(note, str) or len(note) > 1000:
                raise HttpError(400, "expected {\"note\": \"...\"}, 1000 characters at most")
            if not self.store.set_note(int(parts[2]), note):
                raise HttpError(404, "no such deal")
            return {"ok": True, "note": note.strip()}
        if len(parts) == 4 and parts[:2] == ["api", "deals"] and parts[3] in flags:
            if not parts[2].isdigit():
                raise HttpError(400, "deal id must be numeric")
            if not self.store.mark_deal(int(parts[2]), **flags[parts[3]]):
                raise HttpError(404, "no such deal")
            return {"ok": True}
        if parts[:2] == ["api", "sellers"] and len(parts) == 3 and parts[2] in ("block", "unblock"):
            url = body.get("url") if isinstance(body, dict) else None
            if not isinstance(url, str) or not url.startswith("http"):
                raise HttpError(400, "expected {\"url\": \"https://...\"}")
            if parts[2] == "unblock":
                return {"ok": self.store.unblock_seller(url)}
            hidden = self.store.block_seller(url, str(body.get("name") or "")[:80],
                                             str(body.get("platform") or "")[:20])
            return {"ok": True, "hidden": hidden}
        if parts[:2] == ["api", "bot"] and len(parts) == 3:
            if parts[2] == "pause":
                self.store.set_state("paused", str(time.time()))
                log.info("Scanning paused from the site")
                return {"ok": True, "paused": True}
            if parts[2] == "resume":
                self.store.set_state("paused", None)
                log.info("Scanning resumed from the site")
                return {"ok": True, "paused": False}
            if parts[2] == "restart":
                if self.on_config_saved is None:
                    raise HttpError(503, "this server cannot restart itself")
                log.info("Restart asked from the site")
                asyncio.get_running_loop().call_later(0.5, self.on_config_saved)
                return {"ok": True, "restarting": True}
        if parts == ["api", "config"]:
            if not isinstance(body, dict) or not isinstance(body.get("config"), dict):
                raise HttpError(400, "expected {\"config\": {...}}")
            path_on_disk = self.config.source_path
            if path_on_disk is None:
                raise HttpError(503, "this server was started without a config file")
            try:
                save_config(body["config"], path_on_disk)
            except ConfigError as e:
                raise HttpError(400, f"Réglage invalide : {e}") from None
            log.info("Settings saved from the web page to %s", path_on_disk)
            restarting = self.on_config_saved is not None
            if restarting:
                asyncio.get_running_loop().call_later(0.5, self.on_config_saved)
            return {"ok": True, "restarting": restarting}
        raise HttpError(404, "unknown endpoint, see /api")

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
            return Html(DEALS_PAGE)
        if parts == ["reglages"]:
            return Html(SETTINGS_PAGE)
        if len(parts) == 4 and parts[:2] == ["api", "deals"] and parts[3] == "sell":
            if not parts[2].isdigit():
                raise HttpError(400, "deal id must be numeric")
            deal = self.store.get_deal(int(parts[2]))
            if deal is None:
                raise HttpError(404, "no such deal")
            lego_set = deal.get("set") or {}
            known = self.analyzer.catalog.get(lego_set["id"]) if lego_set.get("id") else None
            link = (known.link if known else None) or lego_set.get("link")
            page = await self.shop.details(lego_set["id"], link) if lego_set.get("id") else None
            return sale_info(deal, page)
        if parts == ["api", "photo"]:
            url = arg("u") or ""
            if not url.startswith(PHOTO_PREFIX) or ".." in url:
                raise HttpError(400, "only Avenue de la Brique product photos")
            try:
                async with httpx.AsyncClient(timeout=20, follow_redirects=False) as client:
                    resp = await client.get(url, headers={"User-Agent": USER_AGENT})
                resp.raise_for_status()
            except httpx.HTTPError as e:
                raise HttpError(502, f"photo not loaded: {e}") from None
            return Jpeg(resp.content)
        if parts == ["api", "sellers", "blocked"]:
            return {"sellers": self.store.blocked_sellers()}
        if parts == ["api", "config"]:
            return {"version": __version__,
                    "config": self.config.model_dump(mode="json"),
                    "builtin_banned": {"anywhere": BANNED_PHRASES, "title": BANNED_IN_TITLE},
                    "can_restart": self.on_config_saved is not None}
        if parts == ["api"]:
            return {"name": "lego-scraper api", "version": __version__, "endpoints": [
                "/api/deals?after=0&limit=100", "/health",
                "/vinted/search?q=lego+star+wars&page=1", "/vinted/items/{id}",
                "/vinted/deals?q=lego+star+wars&page=1&enrich=10",
            ]}
        if len(parts) == 4 and parts[:2] == ["api", "deals"] and parts[3] == "market":
            if not parts[2].isdigit():
                raise HttpError(400, "deal id must be numeric")
            market = self.store.deal_market(int(parts[2]))
            if market is None:
                raise HttpError(404, "no market data for this deal")
            return market
        if parts == ["api", "deals"]:
            return self.posted_deals(int_arg("after", 0, 0, 2**62),
                                     int_arg("limit", 100, 1, 500))
        if parts == ["api", "captcha"]:
            lbc = self.leboncoin
            return {"platform": "leboncoin", "running": lbc is not None,
                    "pending": bool(lbc and lbc.captcha_pending),
                    "since": lbc.captcha_since if lbc else None}
        if parts == ["api", "captcha", "screen"]:
            if self.leboncoin is None:
                raise HttpError(404, "LeBonCoin is not running")
            return Jpeg(await self.leboncoin.screenshot())
        if parts == ["health"]:
            return {"ok": True, "version": __version__, "started": STARTED,
                    "paused": self.store.paused}
        if parts[0] != "vinted":
            raise HttpError(404, "unknown endpoint, see /api")
        if self.source is None:
            raise HttpError(503, "Vinted is not enabled in config.yaml")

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

        raise HttpError(404, "unknown endpoint, see /api")

    def posted_deals(self, after: int, limit: int) -> dict:
        stats = self.store.stats(1)
        analyzed = sum(sum(k.values()) for k in stats["by_platform"].values())
        deals = self.store.recent_deals(limit, after)
        sets = self.analyzer.catalog.sets
        for d in deals:  # deals saved before set links were stored
            s = d.get("set")
            if s and s.get("id") in sets:
                s.setdefault("link", sets[s["id"]].link)
                s.setdefault("name", sets[s["id"]].name)
        day_ago = time.time() - 86_400
        return {"version": __version__, "deals": deals,
                "last_24h": {"analyzed": analyzed,
                             "deals": sum(1 for d in deals if d["ts"] >= day_ago)},
                "platforms": self.config.enabled_platforms()}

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
            if (cfg.min_profit is not None and v.profit is not None and not v.extra.get("free")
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
           429: "Too Many Requests", 500: "Internal Server Error", 502: "Bad Gateway",
           503: "Service Unavailable", 403: "Forbidden"}


async def _respond(writer: asyncio.StreamWriter, status: int, body: Any,
                   headers: dict[str, str] | None = None) -> None:
    if isinstance(body, Binary):
        data, kind = bytes(body), body.content_type
    elif isinstance(body, Html):
        data, kind = body.encode("utf-8"), "text/html"
    else:
        data = json.dumps(body, ensure_ascii=False, indent=2).encode("utf-8")
        kind = "application/json"
    head = [f"HTTP/1.1 {status} {_STATUS.get(status, '')}",
            f"Content-Type: {kind}; charset=utf-8", "Cache-Control: no-store",
            f"Content-Length: {len(data)}", "Connection: close"]
    head += [f"{k}: {v}" for k, v in (headers or {}).items()]
    writer.write(("\r\n".join(head) + "\r\n\r\n").encode("latin-1") + data)
    with contextlib.suppress(ConnectionError):
        await writer.drain()


def make_handler(api: Api):
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request_line = await asyncio.wait_for(reader.readline(), timeout=10)
            headers: dict[str, str] = {}
            while True:
                line = await asyncio.wait_for(reader.readline(), timeout=10)
                if not line.strip():
                    break
                name, _, value = line.decode("latin-1").partition(":")
                headers[name.strip().lower()] = value.strip()
            try:
                method, target, _ = request_line.decode("latin-1").split(" ", 2)
            except ValueError:
                return await _respond(writer, 400, {"error": "malformed request"})
            url = urlsplit(target)
            try:
                if method == "GET":
                    body = await api.handle(url.path, parse_qs(url.query))
                elif method == "POST":
                    # A custom header cannot be sent cross-site without a CORS preflight,
                    # which this server never grants: other web pages cannot post here.
                    if headers.get("x-lego") != "1":
                        raise HttpError(403, "missing X-Lego header")
                    length = int(headers.get("content-length") or 0)
                    if length > 200_000:
                        raise HttpError(400, "body too large")
                    raw = await asyncio.wait_for(reader.readexactly(length), timeout=10)
                    try:
                        payload = json.loads(raw or b"null")
                    except json.JSONDecodeError:
                        raise HttpError(400, "body is not JSON") from None
                    body = await api.handle_post_async(url.path, payload)
                else:
                    raise HttpError(405, "only GET and POST are supported")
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


async def start_web(config: AppConfig, analyzer: Analyzer, store: Store,
                    source: VintedSource | None, host: str, port: int,
                    on_config_saved: Callable[[], None] | None = None,
                    leboncoin=None) -> asyncio.Server:
    api = Api(config, source, analyzer, store, on_config_saved, leboncoin)
    server = await asyncio.start_server(make_handler(api), host, port)
    log.info("Deals site on http://%s:%d", "127.0.0.1" if host == "0.0.0.0" else host, port)
    return server


async def serve(config: AppConfig, host: str, port: int) -> int:
    catalog = LegoCatalog.load(config.resolve(config.paths.catalog))
    store = Store(config.resolve(config.paths.database))
    source = VintedSource(domain=config.platforms.vinted.domain)
    await source.start()
    server = await start_web(config, Analyzer(catalog, config, store), store, source, host, port)
    try:
        async with server:
            await server.serve_forever()
    finally:
        await source.close()
        store.close()
    return 0
