"""Scan loop: one asyncio task per platform. Deals go to the store, which the site reads."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import random
from collections.abc import Callable
from dataclasses import dataclass, field

from lego_scraper.analyzer import Analyzer
from lego_scraper.config import AppConfig
from lego_scraper.deal import estimate_negotiation, estimate_profit, listing_age_days
from lego_scraper.market import MarketLookup
from lego_scraper.models import Listing, Verdict
from lego_scraper.serialize import verdict_json
from lego_scraper.shop import ShopPrices
from lego_scraper.sources import RateLimited, Source, SourceError, WaitingForHuman
from lego_scraper.store import SeenListing, Store


@dataclass
class CycleReport:
    fetched: int = 0
    new: int = 0
    enriched: int = 0
    deferred: int = 0
    accepted: int = 0
    rejected: int = 0
    reasons: dict[str, int] = field(default_factory=dict)

    def summary(self) -> str:
        top = ", ".join(f"{k}={v}" for k, v in sorted(self.reasons.items(), key=lambda x: -x[1]))
        return (f"fetched={self.fetched} new={self.new} enriched={self.enriched} "
                f"deferred={self.deferred} accepted={self.accepted} rejected={self.rejected}"
                + (f" [{top}]" if top else ""))


CYCLE_TIMEOUT = 600


class PlatformRunner:
    def __init__(self, platform: str, source: Source, analyzer: Analyzer, store: Store,
                 config: AppConfig, *, silent_warmup: bool = True,
                 on_deal: Callable[[Verdict], None] | None = None,
                 on_progress: Callable[[], None] | None = None,
                 market_source=None):
        self.platform = platform
        self.source = source
        self.analyzer = analyzer
        self.store = store
        self.config = config
        self.on_deal = on_deal  # e.g. print deals in the console for --dry-run
        self.on_progress = on_progress  # e.g. the watchdog heartbeat
        self.log = logging.getLogger(platform)
        self.warming_up = silent_warmup and not self._has_history()
        # Resale is priced where it happens: Vinted's new listings, for every platform.
        self.market = MarketLookup(market_source or source, analyzer, store)
        self.shop = ShopPrices(store)

    def _has_history(self) -> bool:
        row = self.store.db.execute(
            "SELECT 1 FROM listings WHERE platform=? LIMIT 1", (self.platform,)
        ).fetchone()
        return row is not None

    async def run_forever(self, stop: asyncio.Event) -> None:
        scan = self.config.scan
        backoff = scan.backoff_start
        cycle = 0
        if self.warming_up:
            self.log.info("First run: the first cycle only records current listings "
                          "(no alerts for listings that were already online)")
        while not stop.is_set():
            if self.store.paused:  # paused from the site: the web page stays up
                if self.on_progress:
                    self.on_progress()
                with contextlib.suppress(TimeoutError):
                    await asyncio.wait_for(stop.wait(), timeout=5)
                continue
            cycle += 1
            try:
                # A cycle that never ends (a connection hung forever) is cut short here.
                report = await asyncio.wait_for(self.run_cycle(cycle), CYCLE_TIMEOUT)
                self.log.info("Cycle %d done: %s", cycle, report.summary())
                backoff = scan.backoff_start
                delay = scan.interval_seconds + random.uniform(0, scan.jitter_seconds)
            except TimeoutError:
                delay = backoff
                self.log.error("Cycle %d took more than %ds, abandoned", cycle, CYCLE_TIMEOUT)
            except WaitingForHuman as e:
                delay = e.retry_after  # a person is on it: check often, no back-off
                if cycle % 15 == 1:
                    self.log.info("%s", e)
            except RateLimited as e:
                delay = max(e.retry_after, backoff)
                self.log.warning("Rate limited, pausing %.0fs", delay)
                backoff = min(backoff * 2, scan.backoff_max)
            except SourceError as e:
                delay = backoff
                self.log.warning("%s. Retrying in %ss", e, backoff)
                backoff = min(backoff * 2, scan.backoff_max)
            except Exception:
                delay = backoff
                self.log.exception("Unexpected error, retrying in %ss", backoff)
                backoff = min(backoff * 2, scan.backoff_max)
            if self.on_progress:
                self.on_progress()
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(stop.wait(), timeout=delay)

    async def run_cycle(self, cycle: int = 1) -> CycleReport:
        scan = self.config.scan
        report = CycleReport()
        self.market.done_this_cycle = 0
        pages = [1] + (list(scan.deep_pages) if cycle % scan.deep_scan_every == 0 else [])
        searches = self.config.platform(self.platform).searches

        listings: dict[str, Listing] = {}
        for query in searches:
            for page in pages:
                for listing in await self.source.search(query, page):
                    listings.setdefault(listing.id, listing)
        report.fetched = len(listings)

        to_enrich: list[tuple[int, Verdict]] = []
        for listing in listings.values():
            seen = self.store.get(self.platform, listing.id)
            if seen and listing.price >= seen.price:
                continue
            report.new += 1
            verdict = self._check_seller(self.analyzer.evaluate(listing))
            if seen:
                verdict.previous_price = seen.price
            if verdict.needs_enrichment and not self.warming_up:
                to_enrich.append((verdict.extra.get("priority", 1), verdict))
            else:
                await self._finalize(verdict, seen, report)

        to_enrich.sort(key=lambda pv: pv[0])
        budget = scan.max_enrich_per_cycle
        for _priority, verdict in to_enrich:
            if budget <= 0:
                report.deferred += 1  # left unseen: retried next cycle
                continue
            budget -= 1
            listing = verdict.listing
            try:
                listing = await self.source.enrich(listing)
            except RateLimited:
                raise
            except SourceError as e:
                self.log.warning("Could not load details for %s: %s", listing.url, e)
                report.deferred += 1
                continue
            report.enriched += 1
            final = self._check_seller(self.analyzer.evaluate(listing))
            final.previous_price = verdict.previous_price
            if final.needs_enrichment:  # should not happen once enriched
                final.needs_enrichment = False
                final.reason = final.reason or "no_set_id"
            seen = self.store.get(self.platform, listing.id)
            await self._finalize(final, seen, report)

        if self.warming_up:
            self.warming_up = False
            self.log.info("Warm-up done: %d listings recorded, alerts are now live", report.new)
        return report

    def _check_seller(self, v: Verdict) -> Verdict:
        """A seller on the blacklist is rejected before anything else is loaded."""
        if self.store.is_blocked(v.listing.seller_url):
            v.accepted, v.reason = False, "blocked_seller"
            v.detail, v.needs_enrichment = v.listing.seller_name or v.listing.seller_url, False
        return v

    async def _finalize(self, v: Verdict, seen: SeenListing | None,
                        report: CycleReport) -> None:
        li = v.listing
        warmup = self.warming_up
        notified_price = seen.notified_price if seen else None
        if v.needs_enrichment:  # warm-up: record without loading details
            v.accepted, v.reason = False, "warmup"

        if v.accepted and not warmup and not v.extra.get("free") and self.config.deal.live_market:
            # What this exact set sells for, new, without the listing we just found.
            q = await self.market.quote_for(v.match.set.id, exclude=li.id)
            if q:
                v.market_median, v.market_samples = q.median, q.count
                v.extra["market_p25"], v.extra["market_live"] = q.p25, True
                v.extra["market"] = {"set_id": v.match.set.id, "median": q.median,
                                     "p25": q.p25, "count": q.count, "excluded": li.id,
                                     "queries": self.market.queries(v.match.set.id),
                                     "items": q.items}

        if v.accepted:
            deal_cfg = self.config.deal
            age = listing_age_days(li, seen.first_seen if seen else None)
            v.negotiation = estimate_negotiation(v, deal_cfg, age)
            v.profit = estimate_profit(v, v.negotiation, deal_cfg)
            if (deal_cfg.min_profit is not None and v.profit is not None and not v.extra.get("free")
                    and v.profit.profit_target < deal_cfg.min_profit):
                v.accepted, v.reason = False, "low_profit"
                v.detail = f"{v.profit.profit_target:+.0f} € (needs {deal_cfg.min_profit:+.0f} €)"

        if self.analyzer.comparable_price(li, v.match) and v.reason not in (
            "banned_words", "multiple_sets"
        ):
            self.store.record_price(v.match.set.id, self.platform, li.id, li.price)

        notify = v.accepted and not warmup
        if notify and notified_price is not None:
            drop = 100 * (1 - li.price / notified_price)
            notify = drop >= self.config.filters.price_drop_min_pct

        self.store.upsert(
            platform=self.platform, listing_id=li.id, title=li.title, url=li.url,
            price=li.price, set_id=v.match.set.id if v.match else None,
            status="accepted" if v.accepted else "rejected", reason=v.reason, notified=notify,
        )
        if warmup:
            return

        if v.accepted:
            report.accepted += 1
            self.store.record_event(self.platform, "accepted")
            if notify:
                self.log.info("DEAL %s [%s] %.2f EUR, %s%% off: %s", v.match.set.name,
                              v.match.set.id, li.price, v.discount, li.url)
                await self._add_shop_prices(v)
                self.store.record_deal(self.platform, li.id, verdict_json(v),
                                       market=v.extra.get("market"))
                if self.on_deal:
                    self.on_deal(v)
            return

        report.rejected += 1
        report.reasons[v.reason or "?"] = report.reasons.get(v.reason or "?", 0) + 1
        self.store.record_event(self.platform, "rejected", v.reason)

    async def _add_shop_prices(self, v: Verdict) -> None:
        """Today's lowest new price with delivery and the LEGO price, read only for a deal
        about to be shown. The discount is then measured against that live price."""
        lego_set = v.match.set
        price = await self.shop.get(lego_set.id, lego_set.link)
        if price is None:
            return
        v.extra["shop"] = {"best_total": price.best_total, "best_shop": price.best_shop,
                           "lego_price": price.lego_price, "offers": price.offers,
                           "checked_at": price.checked_at}
        if price.best_total:
            v.reference_price = price.best_total
            v.reference_label = "Neuf livré le moins cher"
            v.discount = round(100 * (1 - v.listing.price / price.best_total))
