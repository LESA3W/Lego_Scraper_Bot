"""Scan loop: one asyncio task per platform, sharing the store and the notifier."""

from __future__ import annotations

import asyncio
import contextlib
import logging
import random
import time
from dataclasses import dataclass, field

from lego_scraper.analyzer import Analyzer
from lego_scraper.config import AppConfig, webhook_for
from lego_scraper.deal import estimate_negotiation, estimate_profit, listing_age_days
from lego_scraper.models import Listing, Verdict
from lego_scraper.notifier import deal_embed, digest_embed, reject_embed
from lego_scraper.serialize import verdict_json
from lego_scraper.sources import RateLimited, Source, SourceError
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


class PlatformRunner:
    def __init__(self, platform: str, source: Source, analyzer: Analyzer, store: Store,
                 notifier, config: AppConfig, *, silent_warmup: bool = True):
        self.platform = platform
        self.source = source
        self.analyzer = analyzer
        self.store = store
        self.notifier = notifier
        self.config = config
        self.log = logging.getLogger(platform)
        self.deals_webhook = webhook_for(config, platform, "deals")
        self.rejects_webhook = webhook_for(config, platform, "rejects")
        self.warming_up = silent_warmup and not self._has_history()
        self._digest: list[Verdict] = []
        self._digest_started = time.monotonic()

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
            cycle += 1
            try:
                report = await self.run_cycle(cycle)
                self.log.info("Cycle %d done: %s", cycle, report.summary())
                backoff = scan.backoff_start
                delay = scan.interval_seconds + random.uniform(0, scan.jitter_seconds)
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
            await self._maybe_flush_digest()
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(stop.wait(), timeout=delay)
        await self._maybe_flush_digest(force=True)

    async def run_cycle(self, cycle: int = 1) -> CycleReport:
        scan = self.config.scan
        report = CycleReport()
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
            verdict = self.analyzer.evaluate(listing)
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
            final = self.analyzer.evaluate(listing)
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

    async def _finalize(self, v: Verdict, seen: SeenListing | None,
                        report: CycleReport) -> None:
        li = v.listing
        warmup = self.warming_up
        notified_price = seen.notified_price if seen else None
        if v.needs_enrichment:  # warm-up: record without loading details
            v.accepted, v.reason = False, "warmup"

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
            notify = drop >= self.config.notifications.price_drop_min_pct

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
                self.store.record_deal(self.platform, li.id, verdict_json(v))
                await self.notifier.send(self.deals_webhook, deal_embed(v))  # no-op without one
            return

        report.rejected += 1
        report.reasons[v.reason or "?"] = report.reasons.get(v.reason or "?", 0) + 1
        self.store.record_event(self.platform, "rejected", v.reason)
        mode = self.config.notifications.rejects
        if mode == "each":
            await self.notifier.send(self.rejects_webhook, reject_embed(v))
        elif mode == "digest" and v.reason != "no_set_id":
            self._digest.append(v)

    async def _maybe_flush_digest(self, force: bool = False) -> None:
        minutes = self.config.notifications.digest_minutes
        due = time.monotonic() - self._digest_started >= minutes * 60
        if self._digest and (due or force):
            await self.notifier.send(self.rejects_webhook,
                                     digest_embed(self.platform, self._digest, minutes))
            self._digest = []
        if due or force:
            self._digest_started = time.monotonic()
