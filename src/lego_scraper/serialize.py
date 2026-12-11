"""Turn listings and verdicts into plain JSON, for the API and the deals site."""

from __future__ import annotations

import dataclasses
from enum import Enum
from typing import Any

from lego_scraper.analyzer import REASONS
from lego_scraper.deal import says_sealed
from lego_scraper.models import Verdict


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
            "link": match.set.link, "theme": match.set.theme,
        },
        "reference_price": v.reference_price,
        "reference_label": v.reference_label,
        "discount_pct": v.discount,
        "market_median": v.market_median,
        "market_samples": v.market_samples,
        "previous_price": v.previous_price,
        "market_live": bool(v.extra.get("market_live")),
        "market_p25": v.extra.get("market_p25"),
        "sealed": says_sealed(v.listing),
        "free": bool(v.extra.get("free")),
        "shop": v.extra.get("shop"),
        "negotiation": to_json(v.negotiation),
        "profit": to_json(v.profit),
        "listing": to_json(v.listing),
    }
