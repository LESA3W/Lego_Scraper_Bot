import httpx
import respx
from conftest import make_listing

from lego_scraper.engine import PlatformRunner
from lego_scraper.models import Condition
from lego_scraper.notifier import ConsoleNotifier, DiscordNotifier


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
    notifier = ConsoleNotifier()
    r = PlatformRunner("vinted", source, analyzer, store, notifier, config, silent_warmup=warmup)
    return r, notifier


async def test_first_cycle_is_silent_then_new_listings_alert(analyzer, store, config):
    source = FakeSource([make_listing(id="old", price=20.0)])
    r, notifier = runner(analyzer, store, config, source)

    await r.run_cycle(1)
    assert notifier.sent == [] and source.enrich_calls == 0

    source.listings.append(make_listing(id="new", price=20.0))
    report = await r.run_cycle(2)
    assert report.accepted == 1
    assert len(notifier.sent) == 1 and "75300" in notifier.sent[0]["title"]
    deals = store.recent_deals()  # what the deals site shows
    assert [d["listing"]["id"] for d in deals] == ["new"]
    assert deals[0]["negotiation"]["target"] and deals[0]["profit"]["profit_target"]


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
    r, notifier = runner(analyzer, store, config, source, warmup=False)
    report = await r.run_cycle(1)
    assert source.enrich_calls == 2 and report.deferred == 3
    report = await r.run_cycle(2)  # deferred listings were not marked seen
    assert source.enrich_calls == 4 and len(notifier.sent) == 4


async def test_price_drop_realerts_only_past_threshold(analyzer, store, config):
    listing = make_listing(id="x", price=20.0)
    source = FakeSource([listing])
    r, notifier = runner(analyzer, store, config, source, warmup=False)
    await r.run_cycle(1)
    assert len(notifier.sent) == 1

    source.listings = [make_listing(id="x", price=19.8)]  # 1% drop
    await r.run_cycle(2)
    assert len(notifier.sent) == 1

    source.listings = [make_listing(id="x", price=17.0)]  # 15% drop
    await r.run_cycle(3)
    assert len(notifier.sent) == 2
    assert "Price drop" in notifier.sent[1]["description"]


async def test_deal_alert_shows_negotiation_and_profit(analyzer, store, config):
    source = FakeSource([make_listing(id="d", price=20.0, total_price=21.70)])
    r, notifier = runner(analyzer, store, config, source, warmup=False)
    await r.run_cycle(1)
    fields = {f["name"]: f["value"] for f in notifier.sent[0]["fields"]}
    assert "Aim for" in fields["🤝 Negotiation"]
    assert "negotiated" in fields["💰 Profit if resold"]


async def test_min_profit_filters_thin_deals(analyzer, store, config):
    config.deal.min_profit = 50
    source = FakeSource([make_listing(id="t", price=20.0)])
    r, notifier = runner(analyzer, store, config, source, warmup=False)
    report = await r.run_cycle(1)
    assert notifier.sent == [] and report.reasons == {"low_profit": 1}


@respx.mock
async def test_discord_rate_limit_is_respected():
    route = respx.post("https://discord.test/hook").mock(side_effect=[
        httpx.Response(429, json={"retry_after": 0.01}),
        httpx.Response(204),
    ])
    notifier = DiscordNotifier("Test")
    assert await notifier._post("https://discord.test/hook", {"title": "x"})
    assert route.call_count == 2
    await notifier.close()
