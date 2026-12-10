"""Negotiation target and resale profit for an accepted deal.

The negotiation estimate is a transparent heuristic built from what the bot can
actually observe about the listing, the seller and the market. Every factor that
moves the estimate is returned as a reason, so the alert explains itself. There
is no ground truth for accepted offers yet: treat the number as an opening
strategy, not a promise.

Vinted's buyer protection fee is computed exactly: 0.70 € + 5 % of the item
price (checked against the totals Vinted displays, e.g. 73.00 € -> 4.35 €).
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from lego_scraper.config import DealConfig
from lego_scraper.models import Listing, Verdict
from lego_scraper.text import normalize, phrase_pattern

FIRM = [
    "prix ferme", "ferme et definitif", "non negociable", "pas negociable", "pas de nego",
    "pas de negociation", "aucune nego", "aucune negociation", "pas d'offre", "pas d offre",
    "aucune offre", "prix fixe", "inutile de negocier", "firm price", "no offers",
    "not negotiable", "festpreis", "prezzo fisso", "precio fijo",
]
OPEN = [
    "negociable", "a debattre", "faire offre", "faites vos offres", "faites une offre",
    "ouvert aux offres", "ouverte aux offres", "offre raisonnable", "open to offers", "obo",
    "vhb", "verhandelbar", "trattabile", "acepto ofertas",
]
URGENT = [
    "urgent", "demenagement", "je demenage", "doit partir", "doit vite partir", "cause depart",
    "besoin de place", "manque de place", "je me debarrasse", "vide grenier", "liquidation",
]

_FIRM = [phrase_pattern(p) for p in FIRM]
_OPEN = [phrase_pattern(p) for p in OPEN]
_URGENT = [phrase_pattern(p) for p in URGENT]

DAY = 86_400


# A listing whose title says it is given away, at a symbolic price, is a donation.
FREE_WORDS = ["gratuit", "gratuite", "gratuitement", "a donner", "je donne", "don", "a ceder",
              "free", "zu verschenken", "gratis", "regalo"]
_FREE = [phrase_pattern(p) for p in FREE_WORDS]
FREE_TEXT_MAX_PRICE = 5.0


def is_free(listing: Listing, max_price: float) -> bool:
    """Free or donated: price at most ``max_price`` (Vinted's floor is 1 EUR), or a title that
    says so with a price of a few euros at most."""
    if listing.price <= max_price:
        return True
    return listing.price <= FREE_TEXT_MAX_PRICE and _has(_FREE, normalize(listing.title))


SEALED_WORDS = ["scelle", "scellee", "jamais ouvert", "jamais ouverte", "non ouvert",
                "non ouverte", "sous blister", "sous film", "emballage d origine", "sealed",
                "versiegelt", "ovp"]
_SEALED = [phrase_pattern(p) for p in SEALED_WORDS]


def says_sealed(listing: Listing) -> bool:
    """The text says the box was never opened. Not proof, but the best signal there is
    without looking at the photos."""
    return _has(_SEALED, normalize(f"{listing.title}\n{listing.description}"))


def vinted_buyer_fee(price: float) -> float:
    return round(0.70 + 0.05 * price, 2)


def nice_price(value: float) -> float:
    """Round to what a human would offer: whole euros, or 5 € steps above 100 €."""
    if value >= 100:
        return float(5 * round(value / 5))
    return float(max(1, round(value)))


@dataclass
class Negotiation:
    pct: int
    target: float
    opening: float
    firm: bool = False
    reasons: list[str] = field(default_factory=list)


@dataclass
class Profit:
    resale: float
    resale_basis: str  # "market median (n=12)" or "90% of retail"
    cost_listed: float
    cost_target: float
    profit_listed: float
    profit_target: float

    @property
    def roi_target(self) -> int:
        return round(100 * self.profit_target / self.cost_target) if self.cost_target else 0


def _has(patterns: list[re.Pattern[str]], text: str) -> bool:
    return any(p.search(text) for p in patterns)


def estimate_negotiation(v: Verdict, cfg: DealConfig, age_days: float | None) -> Negotiation:
    li = v.listing
    if v.extra.get("free"):
        return Negotiation(pct=0, target=li.price, opening=li.price, reasons=["free"])
    text = normalize(f"{li.title}\n{li.description}")
    base = cfg.base_negotiation_pct.get(li.platform, 10)
    pct = float(base)
    reasons: list[str] = []

    firm = _has(_FIRM, text)
    if not firm:
        if _has(_OPEN, text):
            pct += 6
            reasons.append("says negotiable")
        if _has(_URGENT, text):
            pct += 4
            reasons.append("seller in a hurry")
        if v.previous_price:
            pct += 3
            reasons.append("already dropped the price")
        if age_days is not None:
            if age_days >= 30:
                pct += 5
                reasons.append(f"online {age_days:.0f} days")
            elif age_days >= 7:
                pct += 3
                reasons.append(f"online {age_days:.0f} days")
            elif age_days < 1 / 24:
                pct -= 2
                reasons.append("just listed, others will see it")
        if li.favourites is not None:
            if li.favourites >= 10:
                pct -= 4
                reasons.append(f"{li.favourites} likes, competition")
            elif li.favourites >= 4:
                pct -= 2
                reasons.append(f"{li.favourites} likes")
        if li.seller_is_pro:
            pct -= 5
            reasons.append("professional seller")
        elif li.seller_reviews is not None:
            if li.seller_reviews >= 200:
                pct -= 2
                reasons.append("experienced seller")
            elif li.seller_reviews <= 5:
                pct += 2
                reasons.append("new seller")
        if v.discount is not None:
            if v.discount >= 50:
                pct -= 4
                reasons.append("already very cheap")
            elif v.discount >= 40:
                pct -= 2
            elif v.discount < 25:
                pct += 2
        if li.price >= 20 and li.price % 10 == 0:
            pct += 2
            reasons.append("round price")
        if li.price < 20:
            pct = min(pct, 15)
    else:
        reasons.append("listing says the price is firm")
        pct = min(pct, 3)

    pct = int(max(0, min(cfg.max_negotiation_pct, round(pct))))
    target = min(li.price, nice_price(li.price * (1 - pct / 100)))
    opening = min(target, nice_price(target - (li.price - target) * 0.6))
    real_pct = round(100 * (1 - target / li.price)) if li.price else 0
    return Negotiation(pct=real_pct, target=target, opening=opening, firm=firm, reasons=reasons)


def _buy_cost(platform: str, price: float, cfg: DealConfig) -> float:
    fee = vinted_buyer_fee(price) if platform == "vinted" else cfg.leboncoin_buyer_fee
    return round(price + fee + cfg.shipping_cost, 2)


def estimate_profit(v: Verdict, nego: Negotiation, cfg: DealConfig) -> Profit | None:
    li = v.listing
    lego = v.match.set if v.match else None
    if v.market_median is not None:
        resale = v.market_median * (1 - cfg.resale_undercut_pct / 100)
        basis = f"market median {v.market_median:.0f} € (n={v.market_samples})"
    elif lego and lego.retail_price and v.extra.get("theme_ratio"):
        # What this theme really sells for on the platforms, as a share of the shop price.
        ratio = v.extra["theme_ratio"]
        resale = lego.retail_price * ratio * (1 - cfg.resale_undercut_pct / 100)
        basis = f"{ratio:.0%} of shop price, {lego.theme} median on the platforms"
    elif lego and lego.retail_price:
        resale = lego.retail_price * cfg.retail_resale_pct / 100
        basis = f"{cfg.retail_resale_pct}% of reference price"
    else:
        return None
    net = resale * (1 - cfg.resale_fee_pct / 100) - cfg.resale_shipping_cost
    cost_listed = _buy_cost(li.platform, li.price, cfg)
    cost_target = _buy_cost(li.platform, nego.target, cfg)
    return Profit(
        resale=round(resale, 2), resale_basis=basis,
        cost_listed=cost_listed, cost_target=cost_target,
        profit_listed=round(net - cost_listed, 2), profit_target=round(net - cost_target, 2),
    )


def listing_age_days(listing: Listing, first_seen: float | None) -> float | None:
    """Platform publication date when known, else when the bot first saw the listing."""
    start = listing.listed_at or first_seen
    if not start:
        return None
    return max(0.0, (time.time() - start) / DAY)
