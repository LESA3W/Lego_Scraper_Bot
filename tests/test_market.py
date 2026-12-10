from conftest import enriched, make_listing

from lego_scraper.engine import PlatformRunner
from lego_scraper.market import comparables, quote
from lego_scraper.models import Condition


def test_the_candidate_is_left_out_of_its_own_market():
    prices = {"a": 180, "b": 185, "c": 175, "d": 190, "e": 180, "found": 120}
    q = quote(prices, exclude="found")
    assert q.median == 180 and q.count == 5
    assert quote(prices).count == 6  # it would have been counted otherwise


def test_absurd_prices_are_dropped():
    prices = {"a": 180, "b": 185, "c": 175, "fig": 15, "bundle": 900}
    q = quote(prices)
    assert q.count == 3 and q.median == 180


def test_too_few_comparables_gives_no_quote():
    assert quote({"a": 100, "b": 110}) is None
    assert quote({"a": 100, "b": 110, "c": 120}, exclude="c") is None


def test_only_new_listings_of_that_exact_set_count(catalog):
    listings = [
        make_listing(id="1", title="Lego 75300 TIE Fighter neuf", price=35),
        make_listing(id="2", title="Lego 75300 scellé", price=36),
        make_listing(id="3", title="Lego 75192 Faucon", price=700),  # another set
        make_listing(id="4", title="Lego 75300", price=20, condition=Condition.VERY_GOOD),
        make_listing(id="5", title="Lot Lego 75300 75192 75011", price=900),  # bulk lot
        make_listing(id="6", title="Lego 75300 boîte vide", price=5),  # junk
    ]
    assert comparables(listings, "75300", catalog) == {"1": 35, "2": 36}


class MarketSource:
    name = "vinted"

    def __init__(self, listings, market):
        self.listings, self.market, self.market_calls = listings, market, 0

    async def search(self, query, page):
        return list(self.listings) if page == 1 else []

    async def enrich(self, listing):
        return listing

    async def market_listings(self, set_id):
        self.market_calls += 1
        return self.market


async def test_deal_is_priced_on_the_live_market(analyzer, store, config):
    config.scan.deep_scan_every = 99
    config.platforms.vinted.searches = ["lego star wars"]
    found = enriched(id="found", price=20.0)
    others = [make_listing(id=f"m{i}", title="Lego 75300 neuf scellé", price=p)
              for i, p in enumerate((60, 62, 58, 61))]
    source = MarketSource([found], [*others, found])
    r = PlatformRunner("vinted", source, analyzer, store, config, silent_warmup=False)
    await r.run_cycle(1)
    deal = store.recent_deals()[0]
    assert deal["market_live"] and deal["market_samples"] == 4
    assert deal["market_median"] == 60.5  # the 20 EUR candidate is not in it
    assert deal["profit"]["resale"] == round(60.5 * 0.95, 2)
    await r.run_cycle(2)
    assert source.market_calls == 1  # cached


def test_max_price(analyzer, config):
    config.filters.max_price = 100
    v = analyzer.evaluate(enriched(title="Lego 75192 Faucon Millenium", price=500.0))
    assert not v.accepted and v.reason == "too_expensive"
