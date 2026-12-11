import asyncio

import httpx

from lego_scraper.shop import ShopPrices, decode, parse_product_page
from lego_scraper.store import Store

OFFER = '''<div class="prodf-px {cls}" data-prix="{prix}" data-total={total}" data-index="1">
  <a href="/go/px/1">
  <span class="prodf-px-logo"><img alt="Acheter LEGO Ideas 21352 chez {shop}" ></span>
  <span class="prodf-px-tot ">{total} &euro;</span></a>
</div>'''
PAGE = (
    '<li><a href="https://www.avenuedelabrique.com/go/lego/10296">'
    '<strong>99.99 &euro;</strong> chez LEGO</a></li>'
    + OFFER.format(cls="on afdp-on", prix="849.99", total="854.98", shop="Jou&eacute;Club")
    + OFFER.format(cls="", prix="867.01", total="852.01", shop="Amazon")
    + OFFER.format(cls="", prix="879", total="888.95", shop="Darty [Marketplace]")
)


def test_lowest_price_is_with_delivery_not_the_first_offer():
    p = parse_product_page(PAGE, now=1.0)
    assert p.best_total == 852.01
    assert p.best_shop == "Amazon"
    assert p.lego_price == 99.99
    assert p.offers == 3


def test_page_without_offers_keeps_the_lego_price():
    p = parse_product_page('<strong>1 049.99 &euro;</strong> chez LEGO')
    assert p.best_total is None and p.offers == 0
    assert p.lego_price == 1049.99


def test_decode_falls_back_to_cp1252():
    assert decode("JouéClub".encode("cp1252")) == "JouéClub"


def test_fetch_is_cached_per_set():
    calls = []

    def handler(request):
        calls.append(request.url)
        return httpx.Response(200, content=PAGE.encode())

    async def run():
        store = Store(":memory:")
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            shop = ShopPrices(store, client)
            a = await shop.get("21352", "https://example.test/p1")
            b = await shop.get("21352", "https://example.test/p1")
        return a, b

    a, b = asyncio.run(run())
    assert a.best_total == b.best_total == 852.01
    assert len(calls) == 1


def test_fetch_failure_returns_none():
    async def run():
        transport = httpx.MockTransport(lambda r: httpx.Response(503))
        async with httpx.AsyncClient(transport=transport) as client:
            return await ShopPrices(Store(":memory:"), client).get("21352", "https://example.test/p1")

    assert asyncio.run(run()) is None
