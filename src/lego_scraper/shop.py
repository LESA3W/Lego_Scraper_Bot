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


class ShopPrices:
    """Fetch a set's page at most once an hour; a failure never blocks a deal."""

    def __init__(self, store, client: httpx.AsyncClient | None = None):
        self.store = store
        self.client = client

    async def get(self, set_id: str, link: str | None) -> ShopPrice | None:
        if not link:
            return None
        cached = self.store.get_shop(set_id, CACHE_SECONDS)
        if cached:
            return ShopPrice(**cached)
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
        price = parse_product_page(decode(resp.content))
        if price.best_total is None and price.lego_price is None:
            log.warning("No shop price found on %s", link)
            return None
        self.store.save_shop(set_id, asdict(price))
        return price
