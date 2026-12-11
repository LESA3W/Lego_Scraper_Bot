from conftest import make_listing

from lego_scraper.config import load_config
from lego_scraper.engine import PlatformRunner
from lego_scraper.models import Condition


class FakeSource:
    name = "vinted"

    def __init__(self, listings):
        self.listings = listings
        self.enrich_calls = 0

    async def search(self, query, page):
        return [li for li in self.listings] if page == 1 else []

    async def enrich(self, listing):
        self.enrich_calls += 1
        listing.description = listing.description or "Neuf, scellé"
        listing.seller_rating, listing.seller_reviews = 4.9, 50
        listing.enriched = True
        return listing


def runner(analyzer, store, config, source, warmup=True):
    config.scan.deep_scan_every = 99
    config.platforms.vinted.searches = ["lego star wars"]
    printed = []
    r = PlatformRunner("vinted", source, analyzer, store, config, silent_warmup=warmup,
                       on_deal=printed.append)
    return r, printed


def shown(store):
    """Listing ids on the deals site, newest first."""
    return [d["listing"]["id"] for d in store.recent_deals()]


async def test_first_cycle_is_silent_then_new_listings_show_up(analyzer, store, config):
    source = FakeSource([make_listing(id="old", price=20.0)])
    r, printed = runner(analyzer, store, config, source)

    await r.run_cycle(1)
    assert shown(store) == [] and source.enrich_calls == 0

    source.listings.append(make_listing(id="new", price=20.0))
    report = await r.run_cycle(2)
    assert report.accepted == 1
    assert shown(store) == ["new"] and len(printed) == 1
    deal = store.recent_deals()[0]
    assert deal["set"]["id"] == "75300"
    assert deal["negotiation"]["target"] and deal["profit"]["profit_target"]


async def test_cheap_rejections_never_load_detail_pages(analyzer, store, config):
    source = FakeSource([
        make_listing(id="a", price=39.0),  # 2% off
        make_listing(id="b", title="Lot Lego Star Wars 75300"),
        make_listing(id="c", title="Lego 75300", condition=Condition.GOOD),
    ])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    report = await r.run_cycle(1)
    assert source.enrich_calls == 0
    assert report.rejected == 3


async def test_enrichment_budget_defers_the_rest(analyzer, store, config):
    config.scan.max_enrich_per_cycle = 2
    source = FakeSource([make_listing(id=str(i), price=20.0) for i in range(5)])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    report = await r.run_cycle(1)
    assert source.enrich_calls == 2 and report.deferred == 3
    await r.run_cycle(2)  # deferred listings were not marked seen
    assert source.enrich_calls == 4 and len(shown(store)) == 4


async def test_price_drop_shows_again_only_past_threshold(analyzer, store, config):
    source = FakeSource([make_listing(id="x", price=20.0)])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    await r.run_cycle(1)
    assert len(shown(store)) == 1

    source.listings = [make_listing(id="x", price=19.8)]  # 1% drop
    await r.run_cycle(2)
    assert len(shown(store)) == 1

    source.listings = [make_listing(id="x", price=17.0)]  # 15% drop
    await r.run_cycle(3)
    deals = store.recent_deals()
    assert len(deals) == 2 and deals[0]["previous_price"] == 19.8  # last price seen


async def test_min_profit_filters_thin_deals(analyzer, store, config):
    config.deal.min_profit = 50
    source = FakeSource([make_listing(id="t", price=20.0)])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    report = await r.run_cycle(1)
    assert shown(store) == [] and report.reasons == {"low_profit": 1}


def test_old_config_with_discord_settings_still_loads(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text(
        "notifications:\n  username: Bot\n  rejects: digest\n  price_drop_min_pct: 8\n"
        "platforms:\n  vinted:\n    enabled: true\n    webhook: https://discord.test/x\n",
        encoding="utf-8")
    config = load_config(path, env_file=tmp_path / "none.env")
    assert config.filters.price_drop_min_pct == 8
    assert config.platforms.vinted.enabled


async def test_deal_shown_gets_live_shop_prices(analyzer, store, config):
    from lego_scraper.shop import ShopPrice

    class FakeShop:
        calls = 0

        async def get(self, set_id, link):
            FakeShop.calls += 1
            return ShopPrice(best_total=80.0, best_shop="Amazon", lego_price=99.99,
                             offers=4, checked_at=1.0)

    source = FakeSource([])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    r.shop = FakeShop()
    source.listings.append(make_listing(id="new", price=20.0))
    await r.run_cycle(1)
    deal = store.recent_deals()[0]
    assert deal["shop"]["best_total"] == 80.0 and deal["shop"]["lego_price"] == 99.99
    assert deal["reference_price"] == 80.0 and deal["discount_pct"] == 75
    assert FakeShop.calls == 1


async def test_blocked_seller_is_never_shown_nor_loaded(analyzer, store, config):
    source = FakeSource([])
    r, _ = runner(analyzer, store, config, source, warmup=False)
    store.block_seller("https://www.vinted.fr/member/1", "arnaqueur", "vinted")
    source.listings.append(make_listing(id="a", price=20.0,
                                        seller_url="https://www.vinted.fr/member/1"))
    report = await r.run_cycle(1)
    assert shown(store) == [] and source.enrich_calls == 0
    assert report.reasons == {"blocked_seller": 1}


def test_blocking_hides_their_deals_and_unblock_lists_back(store):
    store.record_deal("vinted", "x", {"listing": {"seller_url": "https://v/member/2"}})
    store.record_deal("vinted", "y", {"listing": {"seller_url": "https://v/member/3"}})
    assert store.block_seller("https://v/member/2", "bob", "vinted") == 1
    hidden = {d["listing"]["seller_url"]: d["hidden"] for d in store.recent_deals()}
    assert hidden == {"https://v/member/2": True, "https://v/member/3": False}
    assert [b["name"] for b in store.blocked_sellers()] == ["bob"]
    assert store.unblock_seller("https://v/member/2") and store.blocked_sellers() == []
