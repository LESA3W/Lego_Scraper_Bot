"""Vinted source: plain HTTP, no browser, no token.

Vinted's former JSON endpoints (``/api/v2/catalog/items``, ``/api/v2/items/{id}``)
now return 404: the site moved to the Next.js App Router and its server talks to
internal services directly. What the browser fetches when you navigate is the
React Server Components "flight" (request header ``RSC: 1``), which carries the
same JSON the page is rendered from. We read that, and fall back to the
``self.__next_f.push`` chunks of the full HTML page if the flight ever changes.
"""

from __future__ import annotations

import asyncio
import itertools
import json
import logging
import random
import re

import httpx

from lego_scraper import __version__
from lego_scraper.models import Condition, Listing
from lego_scraper.sources import RateLimited, SourceError

log = logging.getLogger("vinted")

USER_AGENT = f"lego-scraper-bot/{__version__} (+https://github.com/lesa3w/Lego_Scraper_Bot)"

PAGE_SIZE = 96  # listings per catalog page

# Vinted shows no listing date in search results, but item ids grow with time. These
# anchors pair an id with the "Ajouté il y a ..." of its page, read on 11 Dec 2026;
# between them the date is interpolated, after the last one extrapolated at the recent
# pace (about 15.6 million ids a day). Good to about two weeks over a year.
_ID_ANCHORS = [  # (item id, unix time)
    (1_641_931_305, 1_670_716_800),   # ~4 years
    (7_376_977_114, 1_762_819_200),   # ~13 months
    (8_242_009_782, 1_773_187_200),   # ~9 months
    (9_350_950_612, 1_783_728_000),   # ~5 months
    (9_945_153_623, 1_789_084_800),   # ~3 months
    (10_403_031_452, 1_792_713_600),  # ~7 weeks
    (10_668_737_367, 1_793_923_200),  # ~5 weeks
    (10_832_422_260, 1_795_132_800),  # ~3 weeks
    (10_960_108_465, 1_795_737_600),  # ~2 weeks
    (11_056_416_006, 1_796_342_400),  # ~1 week
    (11_139_695_972, 1_796_774_400),  # ~2 days
    (11_169_113_950, 1_796_947_200),  # 11 Dec 2026
]
_IDS_PER_SECOND = 15_600_000 / 86_400


def estimate_listed_at(item_id: str | int) -> float | None:
    """Approximate publication time of a Vinted listing from its id."""
    try:
        i = int(item_id)
    except (TypeError, ValueError):
        return None
    first, last = _ID_ANCHORS[0], _ID_ANCHORS[-1]
    if i <= first[0]:
        return float(first[1])
    if i >= last[0]:
        return last[1] + (i - last[0]) / _IDS_PER_SECOND
    for (i0, t0), (i1, t1) in itertools.pairwise(_ID_ANCHORS):
        if i0 <= i <= i1:
            return t0 + (t1 - t0) * (i - i0) / (i1 - i0)
    return None

_RSC_CHUNK = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', re.S)
_CONDITION_IN_LABEL = re.compile(r"(?:condition|etat|état)\s*:\s*([^,]+)", re.I)
_CONDITION_FIELD = re.compile(r'"title":"(?:Condition|État|Etat)","value":"([^"]+)"')
_DESCRIPTION = re.compile(r'"description":"((?:[^"\\]|\\.)*)"')

CONDITIONS = {
    "new with tags": Condition.NEW_WITH_TAGS,
    "neuf avec etiquette": Condition.NEW_WITH_TAGS,
    "neuf avec étiquette": Condition.NEW_WITH_TAGS,
    "new without tags": Condition.NEW_WITHOUT_TAGS,
    "neuf sans etiquette": Condition.NEW_WITHOUT_TAGS,
    "neuf sans étiquette": Condition.NEW_WITHOUT_TAGS,
    "very good": Condition.VERY_GOOD,
    "tres bon etat": Condition.VERY_GOOD,
    "très bon état": Condition.VERY_GOOD,
    "good": Condition.GOOD,
    "bon etat": Condition.GOOD,
    "bon état": Condition.GOOD,
    "satisfactory": Condition.SATISFACTORY,
    "satisfaisant": Condition.SATISFACTORY,
}


def parse_condition(label: str | None) -> Condition:
    if not label:
        return Condition.UNKNOWN
    return CONDITIONS.get(label.strip().lower(), Condition.UNKNOWN)


def rsc_payload(html: str) -> str:
    """Concatenate and unescape the React Server Components chunks of a page."""
    parts = []
    for chunk in _RSC_CHUNK.findall(html):
        try:
            parts.append(json.loads(f'"{chunk}"'))
        except json.JSONDecodeError:
            continue
    return "".join(parts)


def extract_catalog_items(payload: str) -> list[dict]:
    """Find the search result array (objects with a ``productItem``) in the payload."""
    decoder = json.JSONDecoder()
    for m in re.finditer(r'"items":\[\{"id":', payload):
        try:
            items, _ = decoder.raw_decode(payload, m.start() + len('"items":'))
        except json.JSONDecodeError:
            continue
        if items and isinstance(items[0], dict) and "productItem" in items[0]:
            return items
    return []


def _amount(value: dict | None) -> float | None:
    try:
        return float(value["amount"]) if value else None
    except (KeyError, TypeError, ValueError):
        return None


def parse_catalog_item(raw: dict, base_url: str) -> Listing | None:
    p = raw.get("productItem") or {}
    price = _amount(p.get("price"))
    if not p.get("id") or price is None:
        return None
    box = p.get("itemBox") or {}
    label = box.get("accessibilityLabel") or ""
    m = _CONDITION_IN_LABEL.search(label)
    condition = parse_condition(m.group(1)) if m else Condition.UNKNOWN
    if condition == Condition.UNKNOWN and box.get("secondLine"):
        condition = parse_condition(re.split(r"[·•]", box["secondLine"])[-1])
    photos = p.get("photos") or []
    user = p.get("user") or {}
    url = p.get("url") or ""
    return Listing(
        platform="vinted",
        id=str(p["id"]),
        title=p.get("title") or "",
        price=price,
        total_price=_amount(p.get("totalItemPrice")),
        url=url if url.startswith("http") else f"{base_url}{url}",
        condition=condition,
        image=(photos[0].get("url") if photos else None) or p.get("thumbnailUrl") or "",
        images=[ph["url"] for ph in photos if ph.get("url")],
        seller_url=f"{base_url}/member/{user['id']}" if user.get("id") else "",
        seller_is_pro=bool(user.get("isBusiness")),
        favourites=p.get("favouriteCount"),
        listed_at=estimate_listed_at(p["id"]),
    )


def apply_item_page(listing: Listing, payload: str) -> Listing:
    """Fill description, condition and seller info from an item page payload."""
    descriptions = [json.loads(f'"{d}"') for d in _DESCRIPTION.findall(payload)]
    if descriptions:
        listing.description = max(descriptions, key=len)

    # Search results carry the first photo only; the item page has all of them.
    at = payload.find('"photos":[')
    if at >= 0:
        try:
            photos, _ = json.JSONDecoder().raw_decode(payload, at + len('"photos":'))
        except json.JSONDecodeError:
            photos = []
        urls = [ph["url"] for ph in photos if isinstance(ph, dict) and ph.get("url")]
        if urls:
            listing.images = urls
            listing.image = urls[0]

    cond = _CONDITION_FIELD.search(payload)
    if cond:
        parsed = parse_condition(cond.group(1))
        if parsed != Condition.UNKNOWN:
            listing.condition = parsed

    idx = payload.find('"feedback_reputation"')
    if idx >= 0:
        start = payload.rfind('"data":', 0, idx)
        if start >= 0:
            try:
                seller, _ = json.JSONDecoder().raw_decode(payload, start + len('"data":'))
            except json.JSONDecodeError:
                seller = {}
            rep = seller.get("feedback_reputation")
            if rep is not None:
                listing.seller_rating = round(float(rep) * 5, 1)
            if seller.get("feedback_count") is not None:
                listing.seller_reviews = int(seller["feedback_count"])
            listing.seller_name = seller.get("name") or listing.seller_name
            listing.seller_is_pro = bool(seller.get("business", listing.seller_is_pro))

    listing.enriched = True
    return listing


class VintedSource:
    name = "vinted"

    def __init__(self, domain: str = "www.vinted.fr", min_delay: float = 1.5):
        self.base_url = f"https://{domain}"
        self.min_delay = min_delay
        self._client: httpx.AsyncClient | None = None
        self._lock = asyncio.Lock()
        self._last_request = 0.0

    async def start(self) -> None:
        self._client = httpx.AsyncClient(
            headers={"User-Agent": USER_AGENT, "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.5"},
            follow_redirects=True,
            timeout=httpx.Timeout(25.0),
        )

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()

    async def _get(self, url: str, params: dict | None = None, rsc: bool = False) -> str:
        if self._client is None:
            await self.start()
        async with self._lock:  # one request at a time, politely spaced
            loop = asyncio.get_running_loop()
            wait = self._last_request + self.min_delay + random.uniform(0, 1) - loop.time()
            if wait > 0:
                await asyncio.sleep(wait)
            try:
                headers = {"RSC": "1"} if rsc else None
                r = await self._client.get(url, params=params, headers=headers)
            except httpx.HTTPError as e:
                raise SourceError(f"Vinted request failed: {e}") from e
            finally:
                self._last_request = loop.time()
        if r.status_code == 429:
            raise RateLimited(float(r.headers.get("Retry-After", 120)))
        if r.status_code != 200:
            raise SourceError(f"Vinted returned HTTP {r.status_code} for {r.url}")
        return r.text

    async def search(self, query: str, page: int = 1) -> list[Listing]:
        url = f"{self.base_url}/catalog"
        params = {"search_text": query, "order": "newest_first", "page": page}
        # The RSC flight is what Vinted's own app fetches when you navigate: same data as the
        # HTML page, already plain JSON, 28% lighter. The full page is kept as a fallback.
        payload = await self._get(url, params, rsc=True)
        raw_items = extract_catalog_items(payload)
        if not raw_items and '"items":[]' not in payload:
            log.debug("RSC flight had no items, falling back to the HTML page")
            payload = rsc_payload(await self._get(url, params))
            raw_items = extract_catalog_items(payload)
        if not raw_items and '"items":[]' in payload:
            return []
        if not raw_items:
            raise SourceError("Vinted catalog page had no parsable items (layout changed?)")
        listings = [parse_catalog_item(r, self.base_url) for r in raw_items]
        return [item for item in listings if item]

    async def market_listings(self, query: str, max_pages: int = 10) -> list[Listing]:
        """New listings for a query, newest first, up to ``max_pages`` pages (96 each).

        ``status_ids[]`` 1 and 6 are Vinted's "new without tags" and "new with tags".
        Stops at the first short page: there is nothing after it.
        """
        out: list[Listing] = []
        for page in range(1, max_pages + 1):
            params = {"search_text": query, "order": "newest_first",
                      "status_ids[]": ["1", "6"], "page": page}
            payload = await self._get(f"{self.base_url}/catalog", params, rsc=True)
            raw_items = extract_catalog_items(payload)
            if not raw_items and '"items":[]' not in payload:
                raw_items = extract_catalog_items(
                    rsc_payload(await self._get(f"{self.base_url}/catalog", params)))
            listings = [parse_catalog_item(r, self.base_url) for r in raw_items]
            out.extend(item for item in listings if item)
            if len(raw_items) < PAGE_SIZE:
                break
        return out

    async def enrich(self, listing: Listing) -> Listing:
        payload = await self._get(listing.url, rsc=True)
        if '"feedback_reputation"' not in payload and '"description"' not in payload:
            payload = rsc_payload(await self._get(listing.url))
        return apply_item_page(listing, payload)
