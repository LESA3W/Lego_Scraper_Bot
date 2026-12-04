def ids(matches):
    return [m.set.id for m in matches]


def test_id_in_title(catalog):
    assert ids(catalog.find_matches("Lego Star Wars 75300 neuf et emballé")) == ["75300"]


def test_unknown_number_is_ignored(catalog):
    assert catalog.find_matches("Lego 12345 neuf") == []


def test_price_is_not_a_set_number(catalog):
    assert catalog.find_matches("Lego Star Wars", "Vendu 75300 € ferme") == []


def test_piece_count_is_not_a_set_number(catalog):
    assert catalog.find_matches("Grand vaisseau", "Il contient 75313 pièces") == []


def test_postal_code_in_description_is_ignored(catalog):
    # Paris 11e = 75011, which is also a real Star Wars set number.
    assert catalog.find_matches("Lego Faucon Millenium", "Remise en main propre 75011 Paris") == []


def test_phone_number_is_ignored(catalog):
    assert catalog.find_matches("Lego", "Appelez le 06 12 75 300 ou tel 75300") == []


def test_description_needs_prefix_or_name(catalog):
    assert ids(catalog.find_matches("Vaisseau Lego neuf", "Référence 75300")) == ["75300"]
    assert ids(catalog.find_matches("Vaisseau Lego neuf", "Le chasseur TIE 75300")) == ["75300"]


def test_french_name_from_link_slug_helps(catalog):
    matches = catalog.find_matches("Faucon Millenium", "modèle 75192, complet")
    assert ids(matches) == ["75192"]


def test_title_id_ranks_first(catalog):
    matches = catalog.find_matches("Lego 75192 Millennium Falcon UCS", "comme le set 75257")
    assert ids(matches)[0] == "75192"
    assert matches[0].ambiguous


def test_set_without_price_loads(catalog):
    assert catalog.get("75999").retail_price is None
