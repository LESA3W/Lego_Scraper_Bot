import asyncio
import json

import pytest

from lego_scraper.api import Api, HttpError, make_handler
from lego_scraper.sources import RateLimited
from tests.conftest import make_listing


class FakeVinted:
    base_url = "https://www.vinted.fr"

    def __init__(self, listings, rate_limited=False):
        self.listings = listings
        self.rate_limited = rate_limited
        self.enriched = []

    async def search(self, query, page=1):
        if self.rate_limited:
            raise RateLimited(42)
        return list(self.listings)

    async def enrich(self, listing):
        self.enriched.append(listing.id)
        listing.description = listing.description or "Boîte scellée, jamais ouverte."
        listing.seller_rating, listing.seller_reviews = 4.9, 120
        listing.seller_name = "seller"
        listing.enriched = True
        return listing


@pytest.fixture
def api(config, analyzer, store):
    def build(listings, **kw):
        return Api(config, FakeVinted(listings, **kw), analyzer, store)
    return build


async def test_search_returns_plain_json(api):
    result = await api([make_listing()]).handle("/vinted/search", {"q": ["lego"]})
    item = result["items"][0]
    assert result["count"] == 1
    assert item["condition"] == "new_with_tags"
    json.dumps(result)


async def test_deals_include_negotiation_and_profit(api):
    deal = make_listing(id="1", title="Lego Star Wars 75300 neuf", price=20.0)
    junk = make_listing(id="2", title="Lot Lego Star Wars 75300", price=10.0)
    a = api([deal, junk])
    result = await a.handle("/vinted/deals", {})
    assert result["deals_count"] == 1
    d = result["deals"][0]
    assert d["set"]["id"] == "75300"
    assert d["negotiation"]["target"] < 20.0
    assert d["profit"]["profit_target"] > d["profit"]["profit_listed"]
    assert "roi_target" in d["profit"]
    assert result["rejected"] == {"banned_words": 1}
    assert a.source.enriched == ["1"]
    json.dumps(result)


async def test_enrich_budget_marks_the_rest_not_checked(api):
    listings = [make_listing(id=str(i), price=20.0) for i in range(3)]
    result = await api(listings).handle("/vinted/deals", {"enrich": ["1"]})
    assert result["deals_count"] == 1
    assert result["rejected"] == {"not_checked": 2}


async def test_item_details(api):
    result = await api([]).handle("/vinted/items/123", {})
    assert result["seller_rating"] == 4.9
    assert result["description"]


@pytest.mark.parametrize(("path", "query", "status"), [
    ("/nope", {}, 404),
    ("/vinted/items/abc", {}, 400),
    ("/vinted/search", {"page": ["x"]}, 400),
])
async def test_bad_requests(api, path, query, status):
    with pytest.raises(HttpError) as e:
        await api([]).handle(path, query)
    assert e.value.status == status


async def test_http_server_end_to_end(api):
    handler = make_handler(api([make_listing()], rate_limited=True))
    server = await asyncio.start_server(handler, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    async def get(path):
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(f"GET {path} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
        await writer.drain()
        raw = await reader.read()
        writer.close()
        head, _, body = raw.partition(b"\r\n\r\n")
        return head.decode(), json.loads(body)

    async with server:
        head, body = await get("/health")
        assert head.startswith("HTTP/1.1 200") and body["ok"]
        head, body = await get("/vinted/search")
        assert head.startswith("HTTP/1.1 429") and "Retry-After: 42" in head
