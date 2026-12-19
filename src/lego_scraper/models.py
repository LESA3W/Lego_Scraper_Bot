"""Core data types shared by sources, the analyzer, the store and the website."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Condition(StrEnum):
    """Platform-agnostic item condition."""

    NEW_WITH_TAGS = "new_with_tags"
    NEW_WITHOUT_TAGS = "new_without_tags"
    NEW = "new"
    VERY_GOOD = "very_good"
    GOOD = "good"
    SATISFACTORY = "satisfactory"
    UNKNOWN = "unknown"

    @property
    def label(self) -> str:
        return _CONDITION_LABELS[self]


_CONDITION_LABELS = {
    Condition.NEW_WITH_TAGS: "New with tags",
    Condition.NEW_WITHOUT_TAGS: "New without tags",
    Condition.NEW: "New",
    Condition.VERY_GOOD: "Very good",
    Condition.GOOD: "Good",
    Condition.SATISFACTORY: "Satisfactory",
    Condition.UNKNOWN: "Unknown",
}


@dataclass
class Listing:
    """One marketplace listing, normalized across platforms.

    ``enriched`` is True once the detail page has been loaded (full description,
    seller rating, reliable condition). Search results are usually not enriched.
    """

    platform: str
    id: str
    title: str
    price: float
    url: str
    description: str = ""
    total_price: float | None = None  # price including buyer fees, when the platform exposes it
    condition: Condition = Condition.UNKNOWN
    image: str = ""
    images: list[str] = field(default_factory=list)  # every photo, in the seller's order
    seller_name: str = ""
    seller_url: str = ""
    seller_rating: float | None = None  # out of 5
    seller_reviews: int | None = None
    seller_is_pro: bool = False
    location: str = ""
    favourites: int | None = None  # likes, a demand signal (Vinted)
    listed_at: float | None = None  # publication time (epoch) when the platform gives it
    enriched: bool = False

    @property
    def key(self) -> str:
        return f"{self.platform}:{self.id}"

    @property
    def text(self) -> str:
        return f"{self.title}\n{self.description}"


@dataclass(frozen=True)
class LegoSet:
    id: str
    name: str
    retail_price: float | None
    link: str | None = None
    keywords: tuple[str, ...] = ()
    theme: str = "Star Wars"


@dataclass
class Match:
    """A Lego set identified in a listing."""

    set: LegoSet
    score: float
    ambiguous: bool = False  # another plausible set was also found


@dataclass
class Verdict:
    """Outcome of analyzing one listing."""

    listing: Listing
    accepted: bool
    reason: str | None = None  # filter that rejected the listing
    detail: str = ""  # human-readable explanation of the rejection
    match: Match | None = None
    reference_price: float | None = None
    reference_label: str = ""  # "retail" or "market median (n=12)"
    discount: int | None = None  # percent below reference price
    market_median: float | None = None
    market_samples: int = 0
    previous_price: float | None = None  # set when this is a price drop on a known listing
    needs_enrichment: bool = False  # cheap filters passed, detail page required to decide
    negotiation: Any = None  # deal.Negotiation, set on accepted deals
    profit: Any = None  # deal.Profit, set on accepted deals
    extra: dict = field(default_factory=dict)
