# ruff: noqa: E501
from lego_scraper.refresh import decode, merge, parse_list_page

PAGE = """
<ul>
  <li class="lprod">
    <a href="https://www.avenuedelabrique.com/lego-star-wars/75102-le-x-wing-fighter-de-poe/p39" title="x">
      <span class="lprod-lib">
        <strong>LEGO Star Wars 75102 </strong> Le X-Wing Fighter de Poe <em>Poe's X-Wing Fighter</em></span>
      </span>
      <span class="lprod-dat"><span class="lprod-prix">à partir de <span>139.99 &euro;</span></span></span>
    </a>
  </li>
  <li class="lprod">
    <a href="https://www.avenuedelabrique.com/lego-star-wars/75313-at-at-ucs/p7551" title="x">
      <span class="lprod-lib"><strong>LEGO Star Wars 75313 </strong> AT-AT UCS <em>AT-AT - Ultimate Collector Series</em></span>
      <span class="lprod-dat"><span class="lprod-prix">à partir de <span>1 349.95 &euro;</span></span></span>
    </a>
  </li>
  <li class="lprod">
    <a href="https://www.avenuedelabrique.com/lego-brickheadz/40539-ahsoka-tano/p7780" title="x">
      <span class="lprod-lib"><strong>LEGO Star Wars 40539 </strong> Ahsoka Tano</span>
      <span class="lprod-dat"></span>
    </a>
  </li>
</ul>
"""


def test_list_page_is_parsed():
    sets = {s.id: s for s in parse_list_page(PAGE)}
    assert sets["75102"].price == 139.99
    assert sets["75102"].name_en == "Poe's X-Wing Fighter"
    assert sets["75102"].name_fr == "Le X-Wing Fighter de Poe"
    assert sets["75313"].price == 1349.95  # thousands separator
    assert sets["40539"].price is None and "lego-brickheadz" in sets["40539"].link


def test_merge_updates_prices_and_adds_sets():
    catalog = {
        "75102": {"name": "Poe's X-wing Fighter", "original-link": "https://old/p39",
                  "price_ref": 189.99, "keywords": ["lego", "75102", "poe x-wing"]},
        "40539": {"name": "Ahsoka", "original-link": "https://x", "price_ref": 25.49,
                  "keywords": ["lego", "40539"]},
    }
    report = merge(catalog, parse_list_page(PAGE))
    assert catalog["75102"]["price_ref"] == 139.99
    assert catalog["75102"]["keywords"] == ["lego", "75102", "poe x-wing"]  # kept
    assert catalog["40539"]["price_ref"] == 25.49  # no price listed: keep the old one
    assert catalog["75313"]["name"] == "AT-AT - Ultimate Collector Series"
    assert (report.updated, report.added) == (2, 1)


def test_decode_falls_back_to_cp1252():
    assert decode("Étoile".encode()) == "Étoile"
    assert decode("Étoile".encode("cp1252")) == "Étoile"


def test_a_set_listed_in_two_themes_keeps_the_first():
    catalog = {}
    sw = [s for s in parse_list_page(PAGE) if s.id == "75102"]
    report = merge(catalog, sw, "Star Wars")
    merge(catalog, sw, "Icons", report, {"75102"})
    assert catalog["75102"]["theme"] == "Star Wars" and report.added == 1
