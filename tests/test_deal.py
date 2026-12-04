import pytest
from conftest import enriched

from lego_scraper.config import DealConfig
from lego_scraper.deal import (
    estimate_negotiation,
    estimate_profit,
    nice_price,
    vinted_buyer_fee,
)
from lego_scraper.models import Verdict


@pytest.mark.parametrize(("price", "total"), [(73.0, 77.35), (15.0, 16.45), (20.0, 21.70),
                                             (72.95, 77.30), (17.95, 19.55)])
def test_vinted_fee_matches_totals_seen_live(price, total):
    assert round(price + vinted_buyer_fee(price), 2) == total


def accepted(analyzer, **kw) -> Verdict:
    v = analyzer.evaluate(enriched(**kw))
    assert v.accepted, (v.reason, v.detail)
    return v


def test_base_estimate_and_rounding(analyzer):
    v = accepted(analyzer, price=22.0, seller_reviews=50)
    n = estimate_negotiation(v, DealConfig(), age_days=0.5)
    assert n.pct == 9  # 10 % base, rounded to a whole euro: 22 -> 20
    assert n.target == 20.0
    assert n.opening <= n.target


def test_firm_price_caps_the_offer(analyzer):
    v = accepted(analyzer, price=22.0, description="Neuf scellé, prix ferme")
    n = estimate_negotiation(v, DealConfig(), age_days=40)
    assert n.firm and n.pct <= 5
    assert "firm" in n.reasons[0]


def test_motivated_seller_gives_more_room(analyzer):
    calm = accepted(analyzer, price=24.0)
    hurry = accepted(analyzer, price=24.0,
                     description="Neuf scellé, urgent cause déménagement, à débattre")
    cfg = DealConfig()
    assert (estimate_negotiation(hurry, cfg, age_days=10).pct
            > estimate_negotiation(calm, cfg, age_days=0.5).pct)


def test_popular_listing_and_pro_seller_reduce_room(analyzer):
    cfg = DealConfig()
    plain = estimate_negotiation(accepted(analyzer, price=24.0), cfg, age_days=2)
    popular = estimate_negotiation(accepted(analyzer, price=24.0, favourites=15), cfg, age_days=2)
    assert popular.pct < plain.pct
    assert any("likes" in r for r in popular.reasons)


def test_negotiation_never_exceeds_cap(analyzer):
    v = accepted(analyzer, price=20.0, seller_reviews=3,
                 description="Neuf, urgent, déménagement, faites vos offres")
    v.previous_price = 25.0
    n = estimate_negotiation(v, DealConfig(max_negotiation_pct=20), age_days=60)
    assert n.pct <= 20


def test_profit_with_and_without_negotiation(analyzer):
    v = accepted(analyzer, price=20.0, total_price=21.70)  # 75300, reference 39.99
    cfg = DealConfig(shipping_cost=5.0, retail_resale_pct=90)
    n = estimate_negotiation(v, cfg, age_days=1)
    p = estimate_profit(v, n, cfg)
    resale = 39.99 * 0.9
    assert p.resale == round(resale, 2)
    assert p.cost_listed == round(20 + vinted_buyer_fee(20) + 5, 2)
    assert p.profit_listed == round(resale - p.cost_listed, 2)
    assert p.profit_target >= p.profit_listed
    assert "reference" in p.resale_basis


def test_profit_uses_market_median_when_known(analyzer, store):
    for i, price in enumerate([60, 62, 64, 66, 68]):
        store.record_price("75300", "vinted", f"m{i}", price)
    v = accepted(analyzer, price=20.0)
    cfg = DealConfig(resale_undercut_pct=10)
    p = estimate_profit(v, estimate_negotiation(v, cfg, 1), cfg)
    assert p.resale == pytest.approx(64 * 0.9)
    assert "market median" in p.resale_basis


def test_nice_price():
    assert nice_price(81.4) == 81.0
    assert nice_price(143.0) == 145.0
    assert nice_price(0.4) == 1.0
