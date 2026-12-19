"""LeBonCoin source: a real, visible browser with a persistent profile.

LeBonCoin has no public API and protects its pages with a CAPTCHA. The bot
does not try to defeat it: it drives a normal Chromium window whose profile
(cookies included) is kept on disk, and when a CAPTCHA shows up it stops and
waits for a person to solve it, either in that window or from the deals site,
which shows the browser and replays the person's own clicks and drags. Once
solved, the session stays valid for a while.

Listings are read from the ``__NEXT_DATA__`` JSON embedded in each page.
"""

from __future__ import annotations

import asyncio
import json
import logging
import random
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

from lego_scraper.models import Condition, Listing
from lego_scraper.sources import RateLimited, SourceError, WaitingForHuman

log = logging.getLogger("leboncoin")

BASE_URL = "https://www.leboncoin.fr"
CAPTCHA_MARKERS = ("captcha-delivery.com", "On s'assure", "geo.captcha-delivery")

CONDITIONS = {
    "etatneuf": Condition.NEW,
    "tresbonetat": Condition.VERY_GOOD,
    "bonetat": Condition.GOOD,
    "etatsatisfaisant": Condition.SATISFACTORY,
}


def parse_condition(attributes: list[dict]) -> Condition:
    for attr in attributes or []:
        if attr.get("key") == "condition":
            return CONDITIONS.get(str(attr.get("value", "")).lower(), Condition.UNKNOWN)
    return Condition.UNKNOWN


def parse_search_ad(ad: dict) -> Listing | None:
    ad_id = ad.get("list_id")
    price_data = ad.get("price") or []
    # Donations ("Don") have no price at all: treat them as free.
    price = float(price_data[0]) if isinstance(price_data, list) and price_data else 0.0
    if not ad_id or price is None:
        return None
    images = (ad.get("images") or {})
    urls = images.get("urls_large") or images.get("urls") or []
    location = ad.get("location") or {}
    owner = ad.get("owner") or {}
    return Listing(
        platform="leboncoin",
        id=str(ad_id),
        title=ad.get("subject") or "",
        description=ad.get("body") or "",
        price=price,
        url=ad.get("url") or f"{BASE_URL}/ad/jeux_jouets/{ad_id}",
        condition=parse_condition(ad.get("attributes") or []),
        image=urls[0] if urls else "",
        images=list(urls),
        seller_name=owner.get("name") or "",
        seller_url=(f"{BASE_URL}/profile/{owner.get('user_id') or owner.get('store_id')}/offers"
                    if owner.get("user_id") or owner.get("store_id") else ""),
        seller_is_pro=owner.get("type") == "pro",
        location=", ".join(x for x in (location.get("city"), location.get("zipcode")) if x),
        listed_at=parse_date(ad.get("first_publication_date") or ad.get("index_date")),
    )


def parse_date(value: str | None) -> float | None:
    """LeBonCoin dates are "2026-12-04 14:00:00" in French local time."""
    if not value:
        return None
    try:
        return datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return None


def apply_ad_page(listing: Listing, ad: dict) -> Listing:
    listing.description = ad.get("body") or listing.description
    attributes = ad.get("attributes") or []
    cond = parse_condition(attributes)
    if cond != Condition.UNKNOWN:
        listing.condition = cond

    owner = ad.get("owner") or {}
    user_id = owner.get("user_id") or owner.get("store_id")
    if user_id:
        listing.seller_url = f"{BASE_URL}/profile/{user_id}/offers"
    listing.seller_name = owner.get("name") or listing.seller_name
    listing.seller_is_pro = owner.get("type") == "pro" or listing.seller_is_pro

    for attr in attributes:
        key, value = attr.get("key"), attr.get("value")
        try:
            if key == "rating_score":
                listing.seller_rating = round(float(value) * 5, 1)
            elif key == "rating_count":
                listing.seller_reviews = int(value)
        except (TypeError, ValueError):
            pass
    rating = owner.get("rating") or {}
    if listing.seller_rating is None and rating.get("rate") is not None:
        listing.seller_rating = round(float(rating["rate"]) * 5, 1)
    if listing.seller_reviews is None and rating.get("count") is not None:
        listing.seller_reviews = int(rating["count"])

    listing.enriched = True
    return listing


def next_data(html_json: str | None) -> dict:
    if not html_json:
        raise SourceError("LeBonCoin page has no __NEXT_DATA__ (layout changed or blocked)")
    return json.loads(html_json)


class LeboncoinSource:
    name = "leboncoin"

    def __init__(self, profile_dir: Path, shippable_only: bool = True,
                 captcha_timeout: int = 300, on_captcha=None):
        self.profile_dir = Path(profile_dir)
        self.shippable_only = shippable_only
        self.captcha_timeout = captcha_timeout
        self.on_captcha = on_captcha  # optional async callback when a CAPTCHA shows up
        self.captcha_since: float | None = None
        self._pw = None
        self._context = None
        self._page = None

    async def start(self) -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError as e:
            raise SourceError(
                "LeBonCoin needs Playwright: pip install -e .[leboncoin] && "
                "playwright install chromium"
            ) from e
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self._pw = await async_playwright().start()
        self._context = await self._pw.chromium.launch_persistent_context(
            str(self.profile_dir),
            headless=False,
            locale="fr-FR",
            timezone_id="Europe/Paris",
            viewport={"width": 1280, "height": 900},
        )
        pages = self._context.pages
        self._page = pages[0] if pages else await self._context.new_page()
        log.info("Browser ready (profile: %s)", self.profile_dir)

    async def close(self) -> None:
        if self._context:
            await self._context.close()
        if self._pw:
            await self._pw.stop()

    async def _open(self, url: str) -> dict:
        if self._page is None:
            await self.start()
        if self.captcha_since is not None:
            # A CAPTCHA is on screen: do not reload it (that would reset the puzzle under
            # the person solving it). Only look whether it is gone.
            if await self._has_captcha():
                raise WaitingForHuman(20)
            log.info("CAPTCHA solved, scanning again")
            self.captcha_since = None
        await asyncio.sleep(random.uniform(2.0, 4.0))
        try:
            await self._page.goto(url, wait_until="domcontentloaded", timeout=45_000)
            if await self._has_captcha():
                self.captcha_since = time.time()
                log.warning("CAPTCHA shown: solve it from the deals site (or in the window)")
                if self.on_captcha:
                    await self.on_captcha()
                raise WaitingForHuman(20)
            raw = await self._page.locator("#__NEXT_DATA__").text_content(timeout=15_000)
        except (SourceError, RateLimited):
            raise
        except Exception as e:  # Playwright errors: timeout, window closed by hand...
            if "closed" in str(e).lower():
                raise SourceError("LeBonCoin browser window was closed") from e
            raise SourceError(f"LeBonCoin page failed: {type(e).__name__}: {e}") from e
        return next_data(raw)

    # -- Solving the CAPTCHA from the deals site -------------------------------------------
    # The site shows a screenshot of the browser; the person's own clicks and drags on it
    # are replayed in the browser as they happened. Nothing is solved automatically.

    @property
    def captcha_pending(self) -> bool:
        return self.captcha_since is not None

    async def screenshot(self) -> bytes:
        if self._page is None:
            raise SourceError("LeBonCoin browser is not running")
        return await self._page.screenshot(type="jpeg", quality=80)

    async def human_input(self, events: list[dict]) -> bool:
        """Replay a person's pointer events (viewport pixels, milliseconds). Returns whether
        the CAPTCHA is still there afterwards."""
        if self._page is None:
            raise SourceError("LeBonCoin browser is not running")
        mouse, last_t = self._page.mouse, None
        for ev in events[:2000]:
            x, y = float(ev["x"]), float(ev["y"])
            t = float(ev.get("t", 0))
            if last_t is not None:
                await asyncio.sleep(min(max(t - last_t, 0), 500) / 1000)
            last_t = t
            kind = ev.get("type")
            if kind == "down":
                await mouse.move(x, y)
                await mouse.down()
            elif kind == "move":
                await mouse.move(x, y)
            elif kind == "up":
                await mouse.move(x, y)
                await mouse.up()
        await asyncio.sleep(2.5)
        return await self._has_captcha()

    async def _has_captcha(self) -> bool:
        # Normal pages also load the anti-bot script, so a marker alone is not a CAPTCHA:
        # only a page without the site's data block is.
        if await self._page.locator("#__NEXT_DATA__").count():
            return False
        html = await self._page.content()
        return any(marker in html for marker in CAPTCHA_MARKERS)

    async def search(self, query: str, page: int = 1) -> list[Listing]:
        params = {"category": "41", "text": query, "sort": "time", "order": "desc", "page": page}
        if self.shippable_only:
            params["shippable"] = 1
        data = await self._open(f"{BASE_URL}/recherche?{urlencode(params)}")
        search_data = data.get("props", {}).get("pageProps", {}).get("searchData")
        if search_data is None:
            raise SourceError("LeBonCoin search page has no results block (layout changed?)")
        ads = search_data.get("ads") or []
        listings = [parse_search_ad(ad) for ad in ads]
        return [item for item in listings if item]

    async def enrich(self, listing: Listing) -> Listing:
        data = await self._open(listing.url)
        props = data.get("props", {}).get("pageProps", {})
        ad = props.get("ad") or props.get("adView")
        if not ad:
            raise SourceError(f"No ad data on {listing.url}")
        return apply_ad_page(listing, ad)
