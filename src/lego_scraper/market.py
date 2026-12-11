"""What a set really sells for: the other NEW listings of that exact set on the platform.

When the bot finds a candidate deal, it searches the set on the platform with the
"new" condition filters, keeps the listings that are that set and nothing else,
drops the candidate itself and the absurd prices, and takes the median. One search
per set every few hours, cached in the database. The listings used are kept with
the deal, so the site can show them.
"""

from __future__ import annotations

import logging
import statistics
import time
from dataclasses import dataclass, field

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
    items: list[dict] = field(default_factory=list, compare=False)  # kept and dropped


def _item(li: Listing) -> dict:
    return {"id": li.id, "title": li.title, "price": li.price, "url": li.url,
            "image": li.image, "condition": li.condition.value, "listed_at": li.listed_at}


def _price(value) -> float:
    return float(value["price"] if isinstance(value, dict) else value)


def comparables(listings: list[Listing], set_id: str, catalog: LegoCatalog,
                max_age_days: int | None = None) -> dict[str, dict]:
    """listing id -> listing summary, for listings that are this set alone, new, no junk,
    and not older than ``max_age_days`` (a price from two years ago is not the market)."""
    out: dict[str, dict] = {}
    oldest = time.time() - max_age_days * 86_400 if max_age_days else None
    for li in listings:
        if li.condition not in NEW or not li.price or li.price <= 1:
            continue
        if oldest and li.listed_at and li.listed_at < oldest:
            continue
        matches = catalog.find_matches(li.title, "")
        if not matches or matches[0].set.id != set_id or len(matches) >= 3:
            continue
        if not check_text(li.title).ok:
            continue
        out[li.id] = _item(li)
    return out


def quote(found: dict[str, dict | float], exclude: str | None = None) -> Quote | None:
    """Median and lower quartile of the asking prices, without ``exclude`` (the candidate
    itself: a 120 EUR listing among 180 EUR ones must not drag the market down)."""
    others = {lid: v for lid, v in found.items() if lid != exclude}
    if len(others) < MIN_COMPARABLES:
        return None
    first = statistics.median(_price(v) for v in others.values())
    items, kept = [], []
    for lid, v in others.items():
        price = _price(v)
        used = LOW * first <= price <= HIGH * first
        items.append({**(v if isinstance(v, dict) else {"id": lid, "price": price}),
                      "used": used})
        if used:
            kept.append(price)
    if len(kept) < MIN_COMPARABLES:
        return None
    kept.sort()
    items.sort(key=lambda i: (not i["used"], i["price"]))
    p25 = kept[max(0, round(0.25 * (len(kept) - 1)))]
    return Quote(median=round(statistics.median(kept), 2), p25=p25, count=len(kept),
                 items=items)


class MarketLookup:
    def __init__(self, source, analyzer, store: Store, max_per_cycle: int = 5):
        self.source = source
        self.analyzer = analyzer  # its catalog is swapped when the weekly refresh runs
        self.store = store
        self.max_per_cycle = max_per_cycle
        self.done_this_cycle = 0

    @property
    def available(self) -> bool:
        return hasattr(self.source, "market_listings")

    def queries(self, set_id: str) -> list[str]:
        """The set number alone finds the French titles; the full catalog title (the way
        the user searches by hand) finds the listings that copied LEGO's own name."""
        lego = self.analyzer.catalog.get(set_id)
        out = [f"lego {set_id}"]
        if lego and lego.name and not lego.name.startswith("Set "):
            out.append(f"LEGO {lego.theme} {set_id} - {lego.name}")
        return out

    async def quote_for(self, set_id: str, exclude: str) -> Quote | None:
        cached = self.store.get_market(set_id, max_age=CACHE_SECONDS)
        if cached is None:
            if not self.available or self.done_this_cycle >= self.max_per_cycle:
                return None
            self.done_this_cycle += 1
            found: dict[str, Listing] = {}
            try:
                for q in self.queries(set_id):
                    for li in await self.source.market_listings(q):
                        found.setdefault(li.id, li)
            except (RateLimited, SourceError) as e:
                log.warning("Market search for %s failed: %s", set_id, e)
                return None
            cached = comparables(list(found.values()), set_id, self.analyzer.catalog,
                                 self.analyzer.config.filters.max_age_days)
            self.store.save_market(set_id, cached)
            log.info("Market %s: %d listings found, %d comparable", set_id, len(found),
                     len(cached))
        return quote(cached, exclude)
