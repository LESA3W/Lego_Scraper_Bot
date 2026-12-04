from __future__ import annotations

import pytest

from lego_scraper.analyzer import Analyzer
from lego_scraper.catalog import LegoCatalog
from lego_scraper.config import AppConfig
from lego_scraper.models import Condition, LegoSet, Listing
from lego_scraper.store import Store


@pytest.fixture
def catalog() -> LegoCatalog:
    sets = [
        LegoSet("75300", "Imperial TIE Fighter", 39.99,
                "https://www.avenuedelabrique.com/lego-star-wars/75300-chasseur-tie-imperial/p1",
                ("lego", "75300", "tie fighter")),
        LegoSet("75192", "Millennium Falcon", 849.99,
                "https://www.avenuedelabrique.com/lego-star-wars/75192-faucon-millenium/p2",
                ("lego", "75192", "millennium falcon")),
        LegoSet("75011", "Tantive IV", 99.99, None, ("lego", "75011", "tantive")),
        LegoSet("75257", "Millennium Falcon", 169.99, None, ("lego", "75257")),
        LegoSet("75313", "AT-AT UCS", 849.99, None, ("lego", "75313", "at-at")),
        LegoSet("75999", "No Price Set", None, None, ()),
    ]
    return LegoCatalog({s.id: s for s in sets})


@pytest.fixture
def config() -> AppConfig:
    cfg = AppConfig.model_validate({
        "platforms": {"vinted": {"enabled": True}, "leboncoin": {"enabled": True}},
    })
    return cfg


@pytest.fixture
def store() -> Store:
    s = Store(":memory:")
    yield s
    s.close()


@pytest.fixture
def analyzer(catalog, config, store) -> Analyzer:
    return Analyzer(catalog, config, store)


def make_listing(**kw) -> Listing:
    base = dict(
        platform="vinted", id="1", title="Lego Star Wars 75300 neuf", price=20.0,
        url="https://www.vinted.fr/items/1", condition=Condition.NEW_WITH_TAGS,
    )
    base.update(kw)
    return Listing(**base)


def enriched(**kw) -> Listing:
    base = dict(description="Boîte scellée, jamais ouverte.", seller_rating=4.9,
                seller_reviews=120, enriched=True)
    base.update(kw)
    return make_listing(**base)
