"""Configuration: everything lives in ``config.yaml`` (editable from the settings page).

The schema is strict (unknown keys are errors) so a typo fails at startup
instead of silently disabling a filter in the middle of the night.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from lego_scraper.models import Condition


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ScanConfig(_Strict):
    interval_seconds: int = Field(90, ge=20)
    jitter_seconds: int = Field(30, ge=0)
    deep_scan_every: int = Field(5, ge=1, description="Scan extra pages every N cycles")
    deep_pages: list[int] = Field(default_factory=lambda: [2, 3])
    backoff_start: int = Field(30, ge=1)
    backoff_max: int = Field(900, ge=1)
    max_enrich_per_cycle: int = Field(15, ge=0, description="Detail pages opened per cycle at most")


class DiscountConfig(_Strict):
    enabled: bool = True
    min: int = Field(30, ge=-100, le=100)
    max: int = Field(80, ge=-100, le=100)
    max_by_reference: dict[int, int] = Field(
        default_factory=lambda: {150: 65, 400: 50},
        description="Lower scam ceiling for expensive sets: {reference price from: max %}",
    )
    basis: Literal["retail", "market", "best"] = "retail"
    include_fees: bool = Field(True, description="Use the price the buyer pays, fees included")


class MarketConfig(_Strict):
    window_days: int = Field(60, ge=1)
    min_samples: int = Field(5, ge=2)


class SellerConfig(_Strict):
    enabled: bool = True
    min_rating: float = Field(4.0, ge=0, le=5)
    min_reviews: int = Field(3, ge=0)
    allow_pro: bool = True


class FiltersConfig(_Strict):
    min_price: float | None = Field(None, ge=0, description="Reject listings cheaper than this")
    max_price: float | None = Field(None, ge=0, description="Reject listings dearer than this")
    max_age_days: int | None = Field(
        365, ge=1, description="Ignore listings older than this, deals and market alike")
    free_listings: bool = Field(True, description="Always keep free and donated new sets")
    free_max_price: float = Field(1.0, ge=0,
                                  description="At or below this price, a listing counts as free")
    banned_words: bool = True
    extra_banned_words: list[str] = Field(default_factory=list)
    ignored_banned_words: list[str] = Field(
        default_factory=list, description="Built-in banned words to switch off")
    multiple_sets: Literal["reject", "best"] = "reject"
    price_drop_min_pct: float = Field(
        5.0, ge=0, description="Show an already shown listing again if its price drops this much")
    discount: DiscountConfig = Field(default_factory=DiscountConfig)
    market: MarketConfig = Field(default_factory=MarketConfig)
    seller: SellerConfig = Field(default_factory=SellerConfig)


class DealConfig(_Strict):
    """Negotiation and resale profit estimates shown on each deal alert."""

    base_negotiation_pct: dict[str, int] = Field(
        default_factory=lambda: {"vinted": 10, "leboncoin": 15}
    )
    max_negotiation_pct: int = Field(30, ge=0, le=60)
    shipping_cost: float = Field(5.5, ge=0, description="What you pay to receive the set")
    leboncoin_buyer_fee: float = Field(0.0, ge=0)
    resale_undercut_pct: float = Field(0.0, ge=0, le=50,
                                       description="Price below the market median to sell fast")
    retail_resale_pct: int = Field(90, ge=10, le=300,
                                   description="Resale price as % of reference without market data")
    resale_fee_pct: float = Field(0.0, ge=0, le=50, description="Seller fees when you resell")
    resale_shipping_cost: float = Field(0.0, ge=0, description="Shipping you pay when reselling")
    min_profit: float | None = Field(None, description="Only alert above this negotiated profit")
    live_market: bool = Field(
        True, description="Search each deal's set on the platform to price the resale")


# One search per watched theme (the catalog holds the same themes).
DEFAULT_SEARCHES = ("lego star wars", "lego harry potter", "lego icons", "lego ideas",
                    "lego botanical", "lego ninjago", "lego technic")


class PlatformConfig(_Strict):
    enabled: bool = False
    searches: list[str] = Field(default_factory=lambda: list(DEFAULT_SEARCHES))
    allowed_conditions: list[Condition] = Field(default_factory=list)


class VintedConfig(PlatformConfig):
    domain: str = "www.vinted.fr"
    allowed_conditions: list[Condition] = Field(
        default_factory=lambda: [Condition.NEW_WITH_TAGS, Condition.NEW_WITHOUT_TAGS]
    )


class LeboncoinConfig(PlatformConfig):
    allowed_conditions: list[Condition] = Field(default_factory=lambda: [Condition.NEW])
    shippable_only: bool = True
    profile_dir: str = ".browser/leboncoin"
    captcha_timeout_seconds: int = Field(300, ge=30)


class PlatformsConfig(_Strict):
    vinted: VintedConfig = Field(default_factory=VintedConfig)
    leboncoin: LeboncoinConfig = Field(default_factory=LeboncoinConfig)


class PathsConfig(_Strict):
    catalog: str = "data/legos.json"
    database: str = "data/state.db"


class WebConfig(_Strict):
    enabled: bool = True
    host: str = "127.0.0.1"
    port: int = Field(8091, ge=1, le=65535)


class AppConfig(_Strict):
    web: WebConfig = Field(default_factory=WebConfig)
    scan: ScanConfig = Field(default_factory=ScanConfig)
    filters: FiltersConfig = Field(default_factory=FiltersConfig)
    deal: DealConfig = Field(default_factory=DealConfig)
    platforms: PlatformsConfig = Field(default_factory=PlatformsConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)

    base_dir: Path = Field(default=Path("."), exclude=True)
    source_path: Path | None = Field(default=None, exclude=True)

    @model_validator(mode="after")
    def _check(self) -> AppConfig:
        d = self.filters.discount
        if d.min > d.max:
            raise ValueError(f"filters.discount.min ({d.min}) is greater than max ({d.max})")
        return self

    def resolve(self, relative: str) -> Path:
        p = Path(relative)
        return p if p.is_absolute() else (self.base_dir / p).resolve()

    def enabled_platforms(self) -> list[str]:
        return [name for name in ("vinted", "leboncoin") if self.platform(name).enabled]

    def platform(self, name: str) -> PlatformConfig:
        return getattr(self.platforms, name)


def migrate(raw: dict) -> dict:
    """Accept config files written before Discord was dropped (v2.9): the Discord settings
    are removed and the price drop threshold moves to ``filters``."""
    notifications = raw.pop("notifications", None)
    if isinstance(notifications, dict) and "price_drop_min_pct" in notifications:
        filters = raw.setdefault("filters", {}) or {}
        raw["filters"] = filters
        filters.setdefault("price_drop_min_pct", notifications["price_drop_min_pct"])
    for platform in (raw.get("platforms") or {}).values():
        if isinstance(platform, dict):
            platform.pop("webhook", None)
            platform.pop("rejects_webhook", None)
    return raw


class ConfigError(Exception):
    pass


def load_config(path: Path | str = "config.yaml", env_file: Path | str | None = None) -> AppConfig:
    path = Path(path).resolve()
    if not path.exists():
        raise ConfigError(
            f"Config file not found: {path}\nCopy config.example.yaml to config.yaml first."
        )
    load_dotenv(env_file or path.parent / ".env", override=False)
    raw = migrate(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    try:
        config = AppConfig.model_validate(raw)
    except ValidationError as e:
        raise ConfigError(f"Invalid {path.name}:\n{e}") from e
    config.base_dir = path.parent
    config.source_path = path
    return config


def save_config(raw: dict, path: Path) -> AppConfig:
    """Validate ``raw`` and write it to ``path``, keeping the previous file as ``.bak``.

    Raises ConfigError without touching the file if the new settings are invalid.
    """
    try:
        config = AppConfig.model_validate(migrate(raw))
    except ValidationError as e:
        problems = "; ".join(
            f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors())
        raise ConfigError(problems) from e
    path = Path(path)
    data = config.model_dump(mode="json")
    text = ("# Saved from the settings page. The previous version is in "
            f"{path.name}.bak\n\n"
            + yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    if path.exists():
        path.with_name(path.name + ".bak").write_text(path.read_text(encoding="utf-8"),
                                                      encoding="utf-8")
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    config.base_dir = path.parent
    config.source_path = path
    return config
