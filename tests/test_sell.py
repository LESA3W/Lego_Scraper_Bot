from lego_scraper.sell import sale_info, suggested_price
from lego_scraper.shop import parse_details

GALLERY = "".join(
    f'<img data-src="/img/produits/21352/thumbs/21352-la-magie-disney-{n}-17_0x140.jpg">'
    for n in (2, 3, 1, 2))
PAGE = (GALLERY + '<span itemprop="name">21352 : La magie Disney</span>'
        'Octobre&nbsp;<span itemprop="releaseDate">2024</span>'
        '<li>1103 pièces</li><li>4 minifigurines</li>')


def test_details_gallery_is_front_back_built():
    d = parse_details(PAGE, "21352")
    assert d["name_fr"] == "La magie Disney"
    assert d["released"] == "octobre 2024" and d["pieces"] == 1103 and d["minifigs"] == 4
    assert d["photos"]["front"].endswith("disney-2-17_1000x0.jpg")
    assert d["photos"]["back"].endswith("disney-3-17_1000x0.jpg")
    assert d["photos"]["built"].endswith("disney-1-17_1000x0.jpg")


def test_suggested_price_leaves_room_down_to_the_median():
    assert suggested_price(120) == (139, 120)
    assert suggested_price(None) == (None, None)


def test_sale_info_without_market_uses_estimated_resale():
    info = sale_info({"set": {"id": "1"}, "profit": {"resale": 101.0}}, None)
    assert info["ask"] == 109 and info["floor"] is None and info["photos"] == {}
