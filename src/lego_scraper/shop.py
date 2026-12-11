"""Live shop prices for one set, read from its Avenue de la Brique product page.

Only fetched when a deal is about to be shown: shop prices move every day, and
refreshing the whole catalog for every listing would be slow for nothing.
"""

from __future__ import annotations

import html
import logging
import re
import time
from dataclasses import asdict, dataclass

import httpx

from lego_scraper.refresh import USER_AGENT

log = logging.getLogger("shop")

CACHE_SECONDS = 3600

_OFFER = re.compile(
    r'<div class="prodf-px[^"]*" data-prix="[\d.]*" data-total="?([\d.]+)"?(.*?)</div>', re.S)
_SHOP = re.compile(r'alt="Acheter [^"]*? chez ([^"]+)"')
_LEGO = re.compile(r'<strong>([\d\s.,]+)\s*&euro;</strong>\s*chez LEGO')


@dataclass(frozen=True)
class ShopPrice:
    best_total: float | None  # lowest price with delivery, all shops
    best_shop: str | None
    lego_price: float | None  # official LEGO price
    offers: int
    checked_at: float


def _num(text: str) -> float | None:
    try:
        return float(re.sub(r"\s", "", text).replace(",", "."))
    except ValueError:
        return None


def decode(body: bytes) -> str:
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        return body.decode("cp1252", errors="replace")


def parse_product_page(page: str, now: float | None = None) -> ShopPrice:
    offers: list[tuple[float, str | None]] = []
    for m in _OFFER.finditer(page):
        total = _num(m.group(1))
        if total is None or total <= 0:
            continue
        shop = _SHOP.search(m.group(2))
        offers.append((total, html.unescape(shop.group(1)).strip() if shop else None))
    lego = _LEGO.search(page)
    best = min(offers, key=lambda o: o[0]) if offers else (None, None)
    return ShopPrice(best_total=best[0], best_shop=best[1],
                     lego_price=_num(lego.group(1)) if lego else None,
                     offers=len(offers), checked_at=time.time() if now is None else now)


_NAME = re.compile(r'itemprop="name"[^>]*>\s*\d+\s*:\s*([^<]+)<')
_RELEASED = re.compile(r'([A-Za-zéûÉÛ]+)(?:&nbsp;|\s)*<span itemprop="releaseDate">(\d{4})</span>')
_PIECES = re.compile(r'(\d[\d\s.]*)\s*pi(?:è|&egrave;)ces')
_MINIFIGS = re.compile(r'(\d+)\s*minifigurines?')
_PHOTO = r'/img/produits/{id}/thumbs/([^"\'\s]+?)_(?:\d+x\d+)\.(jpg|jpeg|png|webp)'
BASE = "https://www.avenuedelabrique.com"


def parse_details(page: str, set_id: str) -> dict:
    """Facts for a sale listing. The gallery opens on the box front, then the box back,
    then the built set: that is the order of LEGO's own pictures, seen on every set."""
    gallery: list[str] = []
    for m in re.finditer(_PHOTO.format(id=re.escape(set_id)), page):
        url = f"{BASE}/img/produits/{set_id}/thumbs/{m.group(1)}_1000x0.{m.group(2)}"
        if url not in gallery:
            gallery.append(url)
    name = _NAME.search(page)
    released = _RELEASED.search(page)
    pieces = _PIECES.search(page)
    minifigs = _MINIFIGS.search(page)
    return {
        "name_fr": html.unescape(name.group(1)).strip() if name else None,
        "released": f"{released.group(1).lower()} {released.group(2)}" if released else None,
        "pieces": int(re.sub(r"\D", "", pieces.group(1))) if pieces else None,
        "minifigs": int(minifigs.group(1)) if minifigs else None,
        "photos": {k: (gallery[i] if len(gallery) > i else None)
                   for i, k in enumerate(("front", "back", "built"))},
    }


_PRICE_FIELDS = ("best_total", "best_shop", "lego_price", "offers", "checked_at")


class ShopPrices:
    """Fetch a set's page at most once an hour; a failure never blocks a deal."""

    def __init__(self, store, client: httpx.AsyncClient | None = None):
        self.store = store
        self.client = client

    async def _page(self, set_id: str, link: str | None, max_age: float) -> dict | None:
        if not link:
            return None
        cached = self.store.get_shop(set_id, max_age)
        if cached and "details" in cached:
            return cached
        try:
            if self.client is not None:
                resp = await self.client.get(link)
            else:
                async with httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=15,
                                             follow_redirects=True) as client:
                    resp = await client.get(link)
            resp.raise_for_status()
        except httpx.HTTPError as e:
            log.warning("Could not read shop prices for %s: %s", set_id, e)
            return None
        page = decode(resp.content)
        price = parse_product_page(page)
        if price.best_total is None and price.lego_price is None:
            log.warning("No shop price found on %s", link)
            return None
        data = asdict(price) | {"details": parse_details(page, set_id)}
        self.store.save_shop(set_id, data)
        return data

    async def get(self, set_id: str, link: str | None,
                  max_age: float = CACHE_SECONDS) -> ShopPrice | None:
        data = await self._page(set_id, link, max_age)
        return ShopPrice(**{k: data[k] for k in _PRICE_FIELDS}) if data else None

    async def details(self, set_id: str, link: str | None,
                      max_age: float = CACHE_SECONDS) -> dict | None:
        """Today's shop price plus the facts and photos for a sale listing."""
        return await self._page(set_id, link, max_age)
