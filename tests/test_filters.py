import pytest

from lego_scraper.filters import check_text

OK = [
    ("Lego Star Wars 75300 neuf", "Frais de port au minimum si achat en lot"),
    ("Lego Star Wars Lothal Speeder", ""),
    ("Lego X-wing pilot helmet", ""),
    ("Lego 75192 neuf", "Je vends cause manque de place"),
    ("Lego 75192 neuf", "Complet, il ne manque rien, boîte non abîmée"),
    ("Lego 75192", "Aucune pièce manquante"),
    ("Lego 75192 neuf", "Set très recherché, livré rapidement"),
    ("Lego 75192 neuf", "Je vous montre la copie de la facture"),
    # Real titles seen live on Vinted, all legit:
    ("LEGO Star Wars 75404 Acclamator-Class Assault Ship – Starship Collection", ""),
    ("LEGO Star Wars 75353 Verfolgungsjagd auf Endor Diorama NEU & OVP", "Es fehlt nichts"),
    ("LEGO Star Wars 75050 B-Wing - NEUF scellé", "No missing pieces, sealed"),
    ("Lego star wars 75373-1 ambush on mandalore battle pack", ""),
    ("Lego Star Wars 75300 avec ses figurines", "Complet avec toutes les figurines"),
    ("Lego Ideas 21337 neuf", "Jamais monté, boîte scellée"),
]

BAD = [
    ("Lego 75192", "Il manque 2 pièces", "manque"),
    ("Lego 75192", "Boîte vide, sans les pièces", "boite vide"),
    ("Lego 75192", "BOITE ABIMEE sur un coin", "boite abimee"),
    ("Lot Lego Star Wars", "", "lot (title)"),
    ("Lego Star Wars", "Gros lot de 12 sets", "lot de 12"),
    ("Lego Star Wars custom", "", "custom"),
    ("Compatible Lego Star Wars", "", "compatible lego"),
    ("Jeu vidéo Lego Star Wars Switch", "", "jeu video (title)"),
    ("Je recherche Lego 75192", "", "je recherche"),
    ("Minifig seule Dark Vador", "", "minifig seule"),
    ("Lego 75192", "Notice seule", "notice seule"),
    # Real titles seen live on Vinted, all junk:
    ("3x Lego Star Wars Stormtrooper Minifiguren inkl. Artillery Trooper Set 75311", "",
     "minifiguren (title)"),
    ("LEGO Star Wars Imperial TIE Fighter Pilot (codice sw1138) set 75300", "", "sw1138"),
    ("Lego Star Wars Figuren / Set 75016", "", "figuren (title)"),
    ("LEGO Star Wars 9496 . Empty box instruction", "", "empty box"),
    ("Lego 75192", "Leider fehlt ein Teil", "fehlt"),
    ("Lego 75192", "Scatola vuota", "scatola vuota"),
    ("Figurine Lego Star Wars Dark Malak 75379", "", "figurine"),
    ("Lego figurine Mandalorien 75319", "", "figurine"),
    ("Lego 21338 Maison en A - Entièrement démonté", "", "demonte"),
    ("Lego 75192", "Déjà monté une fois puis rangé", "deja monte"),
    ("Lego 75192 neuf", "Boîte ouverte mais sachets intacts", "boite ouverte"),
]


@pytest.mark.parametrize(("title", "description"), OK)
def test_legit_listings_pass(title, description):
    result = check_text(title, description)
    assert result.ok, result.hits


@pytest.mark.parametrize(("title", "description", "expected"), BAD)
def test_scams_and_junk_are_caught(title, description, expected):
    result = check_text(title, description)
    assert not result.ok
    assert any(expected in hit for hit in result.hits), result.hits


def test_extra_banned_words():
    assert not check_text("Lego polybag 30654", "", ["polybag"]).ok


def test_builtin_words_can_be_switched_off():
    assert not check_text("Lego 75192", "Boîte abîmée sur un coin").ok
    result = check_text("Lego 75192", "Boîte abîmée sur un coin",
                        ignored=["abimee", "boite abimee"])
    assert result.ok, result.hits
    assert not check_text("Lot Lego Star Wars", "", ignored=["abimee"]).ok


@pytest.mark.parametrize(("title", "description"), [
    ("Lego Ideas 21319", "Seuls les 2 premiers sachets ont été ouverts ( ils sont complets ), "
                         "les autres sont encore neufs et scellés"),
    ("Lego 75192 neuf", "Boîte déballée pour vérifier le contenu"),
    ("Lego 42115", "La boîte a été ouverte mais rien n'a été monté"),
])
def test_opened_boxes_are_caught_in_any_phrasing(title, description):
    result = check_text(title, description)
    assert not result.ok and any("(opened)" in h for h in result.hits), result.hits


@pytest.mark.parametrize("description", [
    "Neuf, jamais ouvert", "Boîte non ouverte, sachets jamais ouverts",
    "Prix ouvert à la négociation", "Ouvert aux offres raisonnables",
    "Je reste ouvert, n'hésitez pas", "Jamais été ouvert ni monté",
])
def test_unopened_and_price_talk_pass(description):
    result = check_text("Lego 75192 neuf", description)
    assert result.ok, result.hits
