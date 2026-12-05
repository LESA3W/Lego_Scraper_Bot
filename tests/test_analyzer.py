from conftest import enriched, make_listing

from lego_scraper.models import Condition


def test_good_deal_is_accepted_after_enrichment(analyzer):
    first = analyzer.evaluate(make_listing(price=20.0))
    assert not first.accepted and first.needs_enrichment

    final = analyzer.evaluate(enriched(price=20.0))
    assert final.accepted
    assert final.match.set.id == "75300"
    assert final.discount == 50


def test_fees_are_included_by_default(analyzer):
    v = analyzer.evaluate(enriched(price=20.0, total_price=24.0))
    assert v.discount == 40


def test_small_discount_is_rejected_without_extra_request(analyzer):
    v = analyzer.evaluate(make_listing(price=38.0))
    assert v.reason == "discount" and not v.needs_enrichment


def test_too_good_to_be_true(analyzer):
    v = analyzer.evaluate(make_listing(title="Lego 75192 Faucon Millenium", price=40.0))
    assert v.reason == "too_good_to_be_true"


def test_expensive_set_has_a_lower_scam_ceiling(analyzer):
    # Seen live: a 999.99 € Death Star UCS listed at 298 € (69% off). Plausible on a 40 € set,
    # a scam on a 1000 € one.
    v = analyzer.evaluate(make_listing(title="Lego 75313 AT-AT UCS neuf", price=298.0))
    assert v.reason == "too_good_to_be_true"
    v = analyzer.evaluate(make_listing(title="Lego 75313 AT-AT UCS neuf", price=480.0))
    assert v.reason != "too_good_to_be_true"


def test_condition_from_search_rejects_early(analyzer):
    v = analyzer.evaluate(make_listing(condition=Condition.GOOD))
    assert v.reason == "condition"


def test_unknown_condition_needs_detail_page(analyzer):
    v = analyzer.evaluate(make_listing(condition=Condition.UNKNOWN))
    assert v.needs_enrichment


def test_missing_reference_price_does_not_crash(analyzer):
    v = analyzer.evaluate(make_listing(title="Lego 75999 neuf"))
    assert v.reason == "no_reference_price"


def test_bulk_lot_with_many_sets(analyzer):
    v = analyzer.evaluate(make_listing(title="Lego 75300 75192 75257 neufs"))
    assert v.reason == "multiple_sets"


def test_new_seller_without_reviews_is_rejected(analyzer):
    v = analyzer.evaluate(enriched(seller_reviews=0, seller_rating=None))
    assert v.reason == "seller"


def test_low_rated_seller_is_rejected(analyzer):
    v = analyzer.evaluate(enriched(seller_rating=2.5))
    assert v.reason == "seller"


def test_scam_words_in_full_description(analyzer):
    v = analyzer.evaluate(enriched(description="Il manque le pilote"))
    assert v.reason == "banned_words"


def test_no_id_in_title_asks_for_details_first(analyzer):
    v = analyzer.evaluate(make_listing(title="Lego Star Wars vaisseau neuf"))
    assert v.needs_enrichment and v.extra["priority"] == 2
    v = analyzer.evaluate(enriched(title="Lego Star Wars vaisseau neuf", description="Neuf"))
    assert v.reason == "no_set_id"


def test_market_basis_uses_observed_prices(analyzer, store, config):
    for i, price in enumerate([30, 32, 34, 36, 38]):
        store.record_price("75300", "vinted", f"m{i}", price)
    config.filters.discount.basis = "market"
    v = analyzer.evaluate(enriched(price=17.0, total_price=None))
    assert v.reference_price == 34
    assert v.discount == 50
    assert "market" in v.reference_label


def test_listings_under_the_minimum_price_are_rejected(analyzer, config):
    config.filters.min_price = 20
    v = analyzer.evaluate(enriched(price=15.0))
    assert not v.accepted and v.reason == "too_cheap"
    assert analyzer.evaluate(enriched(price=20.0)).accepted


def test_free_listings_skip_price_rules_but_not_scam_checks(analyzer, config):
    config.filters.min_price = 20
    free = analyzer.evaluate(enriched(price=0.0, seller_reviews=0))
    assert free.accepted and free.extra.get("free")
    assert analyzer.evaluate(enriched(price=1.0)).accepted  # Vinted floor
    donated = analyzer.evaluate(enriched(title="Lego 75300 à donner neuf", price=3.0))
    assert donated.accepted and donated.extra.get("free")
    junk = analyzer.evaluate(enriched(title="Lego 75300 gratuit", price=0.0,
                                      description="Boîte vide"))
    assert not junk.accepted and junk.reason == "banned_words"
    used = analyzer.evaluate(enriched(price=0.0, condition=Condition.GOOD))
    assert not used.accepted and used.reason == "condition"
    config.filters.free_listings = False
    assert analyzer.evaluate(enriched(price=0.0)).reason == "missing_price"


def test_resale_uses_what_the_theme_really_sells_for(analyzer, store, config):
    from lego_scraper.deal import estimate_negotiation, estimate_profit

    # 20 listings of other sets of the theme, asking 50% of the shop price.
    for i in range(20):
        store.record_price("75192", "vinted", f"m{i}", 425.0)
    v = analyzer.evaluate(enriched(price=10.0))
    assert v.accepted and v.extra["theme_ratio"] == 0.5
    profit = estimate_profit(v, estimate_negotiation(v, config.deal, None), config.deal)
    assert profit.resale == round(39.99 * 0.5 * 0.95, 2)  # minus the 5% undercut
    assert "Star Wars median" in profit.resale_basis
