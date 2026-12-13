import asyncio
import json

import pytest

from lego_scraper.api import Api, Html, HttpError, make_handler
from lego_scraper.sources import RateLimited
from lego_scraper.store import Store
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


async def test_home_is_the_deals_site(api):
    page = await api([]).handle("/", {})
    assert isinstance(page, Html) and "Lego Scraper" in page
    assert "Réglages" in await api([]).handle("/reglages", {})


async def test_posted_deals_feed(api, store):
    store.record_deal("vinted", "1", {"listing": {"title": "A", "platform": "vinted"}})
    store.record_deal("vinted", "2", {"listing": {"title": "B", "platform": "vinted"}})
    a = api([])
    result = await a.handle("/api/deals", {})
    assert [d["listing"]["title"] for d in result["deals"]] == ["B", "A"]
    first_id = result["deals"][1]["id"]
    newer = await a.handle("/api/deals", {"after": [str(first_id)]})
    assert [d["listing"]["title"] for d in newer["deals"]] == ["B"]


async def test_vinted_endpoints_need_vinted(config, analyzer, store):
    with pytest.raises(HttpError) as e:
        await Api(config, None, analyzer, store).handle("/vinted/search", {})
    assert e.value.status == 503


def test_old_alerts_are_backfilled(tmp_path):
    import sqlite3
    db = tmp_path / "state.db"
    con = sqlite3.connect(db)
    con.executescript("""CREATE TABLE listings (platform TEXT, id TEXT, title TEXT, url TEXT,
        price REAL, set_id TEXT, status TEXT, reason TEXT, notified_price REAL,
        first_seen REAL, last_seen REAL, PRIMARY KEY (platform, id));
        INSERT INTO listings VALUES ('vinted','9','Old deal','https://x',50,'75300',
        'accepted',NULL,50,1,1), ('vinted','8','Never posted','https://y',9,NULL,
        'rejected','discount',NULL,1,1);""")
    con.commit()
    con.close()
    store = Store(db)
    deals = store.recent_deals()
    assert [d["listing"]["title"] for d in deals] == ["Old deal"]
    store.close()
    assert Store(db).recent_deals() == deals  # not backfilled twice


def test_seen_and_hidden_flags(api, store):
    store.record_deal("vinted", "1", {"listing": {"title": "A"}})
    a = api([])
    deal_id = store.recent_deals()[0]["id"]
    assert not store.recent_deals()[0]["seen"]
    a.handle_post(f"/api/deals/{deal_id}/seen", {})
    a.handle_post(f"/api/deals/{deal_id}/hide", {})
    d = store.recent_deals()[0]
    assert d["seen"] and d["hidden"]
    a.handle_post(f"/api/deals/{deal_id}/unhide", {})
    assert not store.recent_deals()[0]["hidden"]
    with pytest.raises(HttpError) as e:
        a.handle_post("/api/deals/999/seen", {})
    assert e.value.status == 404


async def test_settings_are_saved_and_validated(api, tmp_path):
    import yaml

    from lego_scraper.config import load_config

    path = tmp_path / "config.yaml"
    path.write_text("deal:\n  min_profit: 5\n", encoding="utf-8")
    restarted = []
    a = api([])
    a.config = load_config(path)
    a.on_config_saved = lambda: restarted.append(True)

    current = (await a.handle("/api/config", {}))["config"]
    assert current["deal"]["min_profit"] == 5
    current["deal"]["min_profit"] = 12
    current["filters"]["discount"]["max_by_reference"] = {"200": 60}
    result = a.handle_post("/api/config", {"config": current})
    assert result == {"ok": True, "restarting": True}
    saved = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert saved["deal"]["min_profit"] == 12
    assert load_config(path).filters.discount.max_by_reference == {200: 60}
    assert (tmp_path / "config.yaml.bak").read_text(encoding="utf-8").startswith("deal:")

    current["filters"]["discount"]["min"] = 90  # above max: rejected, file untouched
    with pytest.raises(HttpError) as e:
        a.handle_post("/api/config", {"config": current})
    assert e.value.status == 400
    assert load_config(path).deal.min_profit == 12


async def test_post_needs_the_custom_header(api):
    handler = make_handler(api([]))
    server = await asyncio.start_server(handler, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    async with server:
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(b"POST /api/deals/1/seen HTTP/1.1\r\nContent-Length: 2\r\n\r\n{}")
        await writer.drain()
        raw = await reader.read()
        writer.close()
    assert raw.startswith(b"HTTP/1.1 403")


def test_favourites_are_kept_by_the_cleanup(store):
    store.record_deal("vinted", "1", {"listing": {"title": "A"}})
    store.record_deal("vinted", "2", {"listing": {"title": "B"}})
    deals = {d["listing"]["title"]: d["id"] for d in store.recent_deals()}
    store.mark_deal(deals["A"], fav=True)
    assert [d["fav"] for d in store.recent_deals()] == [False, True]
    store.db.execute("UPDATE deals SET ts=0")
    store.prune(keep_days=1)
    assert [d["listing"]["title"] for d in store.recent_deals()] == ["A"]


async def test_block_and_unblock_seller(api, store):
    a = api([])
    url = "https://www.vinted.fr/member/9"
    assert a.handle_post("/api/sellers/block", {"url": url, "name": "bob"})["ok"]
    assert [s["url"] for s in (await a.handle("/api/sellers/blocked", {}))["sellers"]] == [url]
    assert a.handle_post("/api/sellers/unblock", {"url": url}) == {"ok": True}
    with pytest.raises(HttpError) as e:
        a.handle_post("/api/sellers/block", {"url": "javascript:alert(1)"})
    assert e.value.status == 400


def test_pause_resume_from_the_site(api, store):
    a = api([])
    assert a.handle_post("/api/bot/pause", {})["paused"] and store.paused
    assert not a.handle_post("/api/bot/resume", {})["paused"] and not store.paused


async def test_photo_proxy_only_serves_product_photos(api):
    a = api([])
    for bad in ("https://evil.test/x.jpg", "https://www.avenuedelabrique.com/img/produits/../x"):
        with pytest.raises(HttpError) as e:
            await a.handle("/api/photo", {"u": [bad]})
        assert e.value.status == 400


def test_note_on_a_deal(api, store):
    store.record_deal("vinted", "1", {"listing": {"title": "A"}})
    a = api([])
    deal_id = store.recent_deals()[0]["id"]
    saved = a.handle_post(f"/api/deals/{deal_id}/note", {"note": " propose 70 € "})
    assert saved["note"] == "propose 70 €"
    assert store.recent_deals()[0]["note"] == "propose 70 €"
    a.handle_post(f"/api/deals/{deal_id}/note", {"note": ""})
    assert store.recent_deals()[0]["note"] == ""
    with pytest.raises(HttpError) as e:
        a.handle_post(f"/api/deals/{deal_id}/note", {"note": "x" * 1001})
    assert e.value.status == 400
