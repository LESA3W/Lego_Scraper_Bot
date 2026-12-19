"""Parsers are tested on synthetic pages shaped like the real ones (Dec 2026)."""

import json

from lego_scraper.models import Condition
from lego_scraper.sources import leboncoin, vinted


def rsc_page(payload: str) -> str:
    """Wrap a payload the way Next.js streams it, split across two chunks."""
    half = len(payload) // 2
    chunks = [payload[:half], payload[half:]]
    scripts = "".join(f"<script>self.__next_f.push([1,{json.dumps(c)}])</script>" for c in chunks)
    return f"<html><body>{scripts}</body></html>"


CATALOG_ITEM = {
    "id": 11081441382,
    "productItem": {
        "id": 11081441382,
        "title": "Lego Star Wars 75300 neuf et emballé",
        "url": "/items/11081441382-lego-star-wars-75300",
        "price": {"amount": "73.00", "currencyCode": "EUR"},
        "totalItemPrice": {"amount": "77.35", "currencyCode": "EUR"},
        "thumbnailUrl": "https://images1.vinted.net/t/thumb.webp",
        "user": {"id": 27972097, "isBusiness": False},
        "photos": [{"url": "https://images1.vinted.net/t/f800.webp"}],
        "itemBox": {
            "secondLine": "One size · New with tags",
            "accessibilityLabel": "Lego Star Wars 75300, brand: LEGO, condition: New with tags, "
                                  "size: One size, 73.00 €",
        },
    },
}


def test_vinted_catalog_parsing():
    payload = 'xx"filters":{"items":[]},"items":' + json.dumps([CATALOG_ITEM]) + ',"next":1'
    raw = vinted.extract_catalog_items(vinted.rsc_payload(rsc_page(payload)))
    listing = vinted.parse_catalog_item(raw[0], "https://www.vinted.fr")
    assert listing.id == "11081441382"
    assert listing.price == 73.0 and listing.total_price == 77.35
    assert listing.condition == Condition.NEW_WITH_TAGS
    assert listing.url == "https://www.vinted.fr/items/11081441382-lego-star-wars-75300"
    assert listing.image.endswith("f800.webp")
    assert listing.images == ["https://images1.vinted.net/t/f800.webp"]
    assert listing.seller_url == "https://www.vinted.fr/member/27972097"
    assert not listing.enriched


def test_vinted_item_page_enrichment():
    listing = vinted.parse_catalog_item(CATALOG_ITEM, "https://www.vinted.fr")
    payload = (
        '{"description","content":"short"},'
        '{"description":"Lego Star Wars 75300\\nBoîte neuve et scellée"},'
        '{"code":"status","data":{"id":50,"title":"Condition","value":"New without tags"}},'
        '{"data":{"badges":[],"business":false,"feedback_count":600,'
        '"feedback_reputation":0.98,"name":"seller_x"},"type":"seller"},'
        '"photos":[{"id":"a","is_main":true,"url":"https://images1.vinted.net/t/1.webp"},'
        '{"id":"b","is_main":false,"url":"https://images1.vinted.net/t/2.webp"}]'
    )
    vinted.apply_item_page(listing, payload)
    assert listing.enriched
    assert "scellée" in listing.description
    assert listing.condition == Condition.NEW_WITHOUT_TAGS
    assert listing.seller_rating == 4.9 and listing.seller_reviews == 600
    assert listing.seller_name == "seller_x"
    assert [u.rsplit("/", 1)[1] for u in listing.images] == ["1.webp", "2.webp"]
    assert listing.image.endswith("1.webp")


def test_vinted_condition_labels_in_both_languages():
    assert vinted.parse_condition("Neuf avec étiquette") == Condition.NEW_WITH_TAGS
    assert vinted.parse_condition("Very good") == Condition.VERY_GOOD
    assert vinted.parse_condition("whatever") == Condition.UNKNOWN


def test_leboncoin_search_ad():
    ad = {
        "list_id": 3134269670, "subject": "Lego 75271 Landspeeder", "body": "Neuf",
        "price": [45], "url": "https://www.leboncoin.fr/ad/jeux_jouets/3134269670",
        "images": {"urls_large": ["https://img.leboncoin.fr/large.jpg"]},
        "location": {"city": "Bordeaux", "zipcode": "33000"},
        "owner": {"name": "quentin", "type": "private"},
        "attributes": [{"key": "condition", "value": "etatneuf"}],
    }
    listing = leboncoin.parse_search_ad(ad)
    assert listing.price == 45.0
    assert listing.condition == Condition.NEW
    assert listing.location == "Bordeaux, 33000"
    assert listing.description == "Neuf"


def test_leboncoin_ad_page():
    listing = leboncoin.parse_search_ad({"list_id": 1, "price": [10], "subject": "x"})
    ad = {
        "body": "Jamais ouvert",
        "owner": {"user_id": "abc", "name": "quentin", "type": "private",
                  "rating": {"rate": 1.0, "count": 1}},
        "attributes": [{"key": "condition", "value": "etatneuf"}],
    }
    leboncoin.apply_ad_page(listing, ad)
    assert listing.enriched and listing.condition == Condition.NEW
    assert listing.seller_rating == 5.0 and listing.seller_reviews == 1
    assert listing.seller_url.endswith("/profile/abc/offers")
