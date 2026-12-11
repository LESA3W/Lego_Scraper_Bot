"""What is needed to put a bought set back on sale: price advice and listing facts."""

from __future__ import annotations

import math


def suggested_price(market_median: float | None) -> tuple[int | None, int | None]:
    """(asking price, lowest price to accept). Asks about 10 % over the median of the other new
    listings, ending in 9, so there is room to negotiate down to the median."""
    if not market_median:
        return None, None
    return math.ceil(market_median * 1.1 / 10) * 10 - 1, round(market_median)


def sale_info(deal: dict, page: dict | None) -> dict:
    lego_set = deal.get("set") or {}
    details = (page or {}).get("details") or {}
    ask, floor = suggested_price(deal.get("market_median"))
    if ask is None and (deal.get("profit") or {}).get("resale"):
        ask = math.ceil(deal["profit"]["resale"] / 10) * 10 - 1
    return {
        "set_id": lego_set.get("id"),
        "theme": lego_set.get("theme"),
        "name_en": lego_set.get("name"),
        "name_fr": details.get("name_fr"),
        "released": details.get("released"),
        "pieces": details.get("pieces"),
        "minifigs": details.get("minifigs"),
        "photos": details.get("photos") or {},
        "best_total": (page or {}).get("best_total"),
        "best_shop": (page or {}).get("best_shop"),
        "lego_price": (page or {}).get("lego_price"),
        "checked_at": (page or {}).get("checked_at"),
        "market_median": deal.get("market_median"),
        "market_samples": deal.get("market_samples"),
        "ask": ask,
        "floor": floor,
    }
