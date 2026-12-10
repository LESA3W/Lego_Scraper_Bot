"""What a set really sells for: the other NEW listings of that exact set on the platform.

When the bot finds a candidate deal, it searches the set number with the "new"
condition filters, keeps the listings that are that set and nothing else, drops
the candidate itself and the absurd prices, and takes the median. One search per
set every few hours, cached in the database.
"""

from __future__ import annotations

import logging
import statistics
from dataclasses import dataclass

from lego_scraper.catalog import LegoCatalog
from lego_scraper.filters import check_text
from lego_scraper.models import Condition, Listing
from lego_scraper.sources import RateLimited, SourceError
from lego_scraper.store import Store

log = logging.getLogger("market")

NEW = {Condition.NEW_WITH_TAGS, Condition.NEW_WITHOUT_TAGS, Condition.NEW}
CACHE_SECONDS = 6 * 3600
MIN_COMPARABLES = 3
# Around the first median: below 40% it is a minifigure or a scam, above 250% a bundle.
LOW, HIGH = 0.4, 2.5


@dataclass(frozen=True)
class Quote:
    median: float
    p25: float
    count: int


def comparables(listings: list[Listing], set_id: str, catalog: LegoCatalog) -> dict[str, float]:
    """listing id -> asking price, for listings that are this set alone, new, without junk."""
    out: dict[str, float] = {}
    for li in listings:
        if li.condition not in NEW or not li.price or li.price <= 1:
            continue
        matches = catalog.find_matches(li.title, "")
        if not matches or matches[0].set.id != set_id or len(matches) >= 3:
            continue
        if not check_text(li.title).ok:
            continue
        out[li.id] = li.price
    return out


def quote(prices: dict[str, float], exclude: str | None = None) -> Quote | None:
    """Median and lower quartile of the asking prices, without ``exclude`` (the candidate
    itself: a 120 EUR listing among 180 EUR ones must not drag the market down)."""
    values = [p for lid, p in prices.items() if lid != exclude]
    if len(values) < MIN_COMPARABLES:
        return None
    first = statistics.median(values)
    kept = sorted(p for p in values if LOW * first <= p <= HIGH * first)
    if len(kept) < MIN_COMPARABLES:
        return None
    p25 = kept[max(0, round(0.25 * (len(kept) - 1)))]
    return Quote(median=round(statistics.median(kept), 2), p25=p25, count=len(kept))


class MarketLookup:
    def __init__(self, source, analyzer, store: Store, max_per_cycle: int = 10):
        self.source = source
        self.analyzer = analyzer  # its catalog is swapped when the weekly refresh runs
        self.store = store
        self.max_per_cycle = max_per_cycle
        self.done_this_cycle = 0

    @property
    def available(self) -> bool:
        return hasattr(self.source, "market_listings")

    async def quote_for(self, set_id: str, exclude: str) -> Quote | None:
        cached = self.store.get_market(set_id, max_age=CACHE_SECONDS)
        if cached is None:
            if not self.available or self.done_this_cycle >= self.max_per_cycle:
                return None
            self.done_this_cycle += 1
            try:
                listings = await self.source.market_listings(set_id)
            except (RateLimited, SourceError) as e:
                log.warning("Market search for %s failed: %s", set_id, e)
                return None
            cached = comparables(listings, set_id, self.analyzer.catalog)
            self.store.save_market(set_id, cached)
            log.info("Market %s: %d comparable new listings", set_id, len(cached))
        return quote(cached, exclude)
