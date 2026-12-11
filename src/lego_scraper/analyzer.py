"""Decide whether a listing is a deal worth posting.

Two passes, cheapest first:

1. On search results: price, set identification, scam keywords, condition and
   discount. Most listings die here without any extra request.
2. Survivors that still lack information (seller rating, full description,
   condition) are flagged ``needs_enrichment``; the engine loads their detail
   page and calls ``evaluate`` again.
"""

from __future__ import annotations

import statistics
import time

from lego_scraper.catalog import LegoCatalog
from lego_scraper.config import AppConfig, PlatformConfig
from lego_scraper.deal import is_free
from lego_scraper.filters import check_text
from lego_scraper.models import Condition, Listing, Match, Verdict
from lego_scraper.store import Store

NEW_CONDITIONS = {Condition.NEW, Condition.NEW_WITH_TAGS, Condition.NEW_WITHOUT_TAGS}

# Reasons, in the order they are checked.
REASONS = {
    "missing_price": "No price",
    "too_cheap": "Price below the configured minimum",
    "too_expensive": "Price above the configured maximum",
    "too_old": "Listing older than the configured maximum age",
    "no_set_id": "No known Lego set number",
    "multiple_sets": "Several sets in one listing (bulk lot)",
    "banned_words": "Scam or junk keywords",
    "condition": "Condition not allowed",
    "no_reference_price": "No reference price for this set",
    "discount": "Discount outside the configured range",
    "too_good_to_be_true": "Discount suspiciously high (likely scam)",
    "seller": "Seller does not meet criteria",
    "blocked_seller": "Seller on your blacklist",
    "low_profit": "Resale profit below the configured minimum",
}


def max_discount_for(reference: float | None, default_max: int, tiers: dict[int, int]) -> int:
    """Plausible discount ceiling: a 1000 € set at 70% off is a scam far more often than a
    30 € one. Tiers map a reference price threshold to a lower ceiling."""
    ceiling = default_max
    for threshold, tier_max in sorted(tiers.items()):
        if reference is not None and reference >= threshold:
            ceiling = min(ceiling, tier_max)
    return ceiling


THEME_RATIO_MIN_SAMPLES = 20
THEME_RATIO_TTL = 3600


class Analyzer:
    def __init__(self, catalog: LegoCatalog, config: AppConfig, store: Store):
        self.catalog = catalog
        self.config = config
        self.store = store
        self._ratios: dict[str, float] = {}
        self._ratios_at = -THEME_RATIO_TTL

    def theme_ratios(self) -> dict[str, float]:
        """Per theme, the median of (asking price on the platforms / lowest shop price), from
        the new listings the bot has seen. Icons sells close to the shop price, Ninjago far
        below it: one fixed percentage for every theme is wrong. Refreshed hourly."""
        now = time.monotonic()
        if now - self._ratios_at < THEME_RATIO_TTL:
            return self._ratios
        by_theme: dict[str, list[float]] = {}
        for set_id, price in self.store.latest_prices(self.config.filters.market.window_days):
            lego = self.catalog.get(set_id)
            if lego and lego.retail_price and price > 1:
                ratio = price / lego.retail_price
                if 0.05 < ratio < 3:
                    by_theme.setdefault(lego.theme, []).append(ratio)
        self._ratios = {t: round(statistics.median(r), 3) for t, r in by_theme.items()
                        if len(r) >= THEME_RATIO_MIN_SAMPLES}
        self._ratios_at = now
        return self._ratios

    def evaluate(self, listing: Listing) -> Verdict:
        cfg = self.config.filters
        platform_cfg: PlatformConfig = self.config.platform(listing.platform)

        if listing.price is None or listing.price < 0:
            return self._reject(listing, "missing_price")
        # Free and donated sets are rare and the best deal there is: they skip every price rule
        # (minimum price, discount window, scam ceiling, seller bar) but still have to be the
        # real set, in an accepted condition, without junk words.
        free = cfg.free_listings and is_free(listing, cfg.free_max_price)
        if not free and listing.price <= 0:
            return self._reject(listing, "missing_price")
        if cfg.max_age_days and listing.listed_at:
            age_days = (time.time() - listing.listed_at) / 86_400
            if age_days > cfg.max_age_days:
                return self._reject(listing, "too_old", f"{age_days:.0f} days")
        if cfg.max_price is not None and listing.price > cfg.max_price:
            return self._reject(listing, "too_expensive",
                                f"{listing.price:.2f} € > {cfg.max_price:g} €")
        if not free and cfg.min_price is not None and listing.price < cfg.min_price:
            return self._reject(listing, "too_cheap",
                                f"{listing.price:.2f} € < {cfg.min_price:g} €")

        matches = self.catalog.find_matches(listing.title, listing.description)
        if not matches:
            if not listing.enriched and not listing.description:
                # The set number may only be in the description: worth a look, low priority.
                return Verdict(listing, accepted=False, needs_enrichment=True,
                               extra={"priority": 2})
            return self._reject(listing, "no_set_id")
        if len(matches) >= 3 and cfg.multiple_sets == "reject":
            ids = ", ".join(m.set.id for m in matches[:5])
            return self._reject(listing, "multiple_sets", ids, match=matches[0])
        match = matches[0]

        if cfg.banned_words:
            text_check = check_text(listing.title, listing.description, cfg.extra_banned_words,
                                    ignored=cfg.ignored_banned_words)
            if not text_check.ok:
                return self._reject(listing, "banned_words", ", ".join(text_check.hits), match)

        allowed = set(platform_cfg.allowed_conditions)
        if allowed and listing.condition != Condition.UNKNOWN and listing.condition not in allowed:
            return self._reject(listing, "condition", listing.condition.label, match)

        verdict = Verdict(listing, accepted=False, match=match)
        if free:
            verdict.extra["free"] = True
        self._price(verdict, match)
        if verdict.reference_price is None and not free:
            return self._reject(listing, "no_reference_price", match.set.id, match)

        d = cfg.discount
        if d.enabled and verdict.discount is not None and not free:
            ceiling = max_discount_for(verdict.reference_price, d.max, d.max_by_reference)
            if verdict.discount > ceiling:
                return self._reject(
                    listing, "too_good_to_be_true",
                    f"{verdict.discount}% off a {verdict.reference_price:.0f} € set "
                    f"(max {ceiling}%)", match, verdict)
            if verdict.discount < d.min:
                return self._reject(listing, "discount",
                                    f"{verdict.discount}% off (needs {d.min}-{d.max}%)",
                                    match, verdict)

        if allowed and listing.condition == Condition.UNKNOWN and listing.enriched:
            return self._reject(listing, "condition", "unknown", match, verdict)

        s = cfg.seller
        if s.enabled and listing.enriched and not free:
            if listing.seller_is_pro and not s.allow_pro:
                return self._reject(listing, "seller", "professional seller", match, verdict)
            reviews = listing.seller_reviews or 0
            if reviews < s.min_reviews:
                return self._reject(listing, "seller",
                                    f"{reviews} reviews (needs {s.min_reviews})", match, verdict)
            if listing.seller_rating is not None and listing.seller_rating < s.min_rating:
                return self._reject(listing, "seller",
                                    f"rated {listing.seller_rating:.1f}/5 (needs {s.min_rating})",
                                    match, verdict)

        needs_detail = not listing.enriched and (
            s.enabled or not listing.description or listing.condition == Condition.UNKNOWN
        )
        if needs_detail:
            verdict.needs_enrichment = True
            verdict.extra["priority"] = 1
            return verdict

        verdict.accepted = True
        return verdict

    def comparable_price(self, listing: Listing, match: Match | None) -> bool:
        """Whether this listing's price may feed the market median for its set."""
        if match is None or match.ambiguous:
            return False
        if is_free(listing, self.config.filters.free_max_price):
            return False  # a donation says nothing about the market price
        allowed = set(self.config.platform(listing.platform).allowed_conditions) or NEW_CONDITIONS
        return listing.condition in allowed

    def _price(self, verdict: Verdict, match: Match) -> None:
        listing = verdict.listing
        d = self.config.filters.discount
        m = self.config.filters.market
        price = listing.total_price if d.include_fees and listing.total_price else listing.price

        median, n = self.store.market_median(match.set.id, m.window_days,
                                             exclude=(listing.platform, listing.id))
        if n >= m.min_samples:
            verdict.market_median, verdict.market_samples = median, n

        retail = match.set.retail_price
        market = verdict.market_median
        if d.basis == "retail" or (d.basis == "market" and market is None):
            ref, label = retail, "retail"
        elif d.basis == "market":
            ref, label = market, f"market median (n={n})"
        elif retail is not None and (market is None or retail >= market):
            ref, label = retail, "retail"
        else:
            ref, label = market, f"market median (n={n})"

        if ref is None and retail is None and market is not None:
            ref, label = market, f"market median (n={n})"
        verdict.reference_price, verdict.reference_label = ref, label
        ratio = self.theme_ratios().get(match.set.theme)
        if ratio:
            verdict.extra["theme_ratio"] = ratio
        if ref:
            verdict.discount = round(100 * (1 - price / ref))

    @staticmethod
    def _reject(listing: Listing, reason: str, detail: str = "", match: Match | None = None,
                verdict: Verdict | None = None) -> Verdict:
        v = verdict or Verdict(listing, accepted=False, match=match)
        v.accepted = False
        v.needs_enrichment = False
        v.reason = reason
        v.detail = detail
        v.match = v.match or match
        return v
