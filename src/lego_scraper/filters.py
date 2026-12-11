"""Scam and junk detection on listing text.

Keywords are mostly French (the listings are), plus the common English,
German, Italian, Spanish and Dutch ones: Vinted France also shows listings
from those countries. Matching is whole-word on normalized text (accents
stripped), and "safe phrases" are removed first so that reassurances like
"ne manque rien" or shipping notes like "frais réduits si achat en lot" do not
trigger a rejection.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from lego_scraper.text import normalize, phrase_pattern

# Phrases that contain a banned word but mean the opposite, or are boilerplate.
SAFE_PHRASES = [
    "ne manque rien",
    "rien ne manque",
    "il ne manque rien",
    "aucune piece manquante",
    "aucune piece ne manque",
    "pas de piece manquante",
    "manque de place",
    "manque de temps",
    "faute de place",
    "sans piece manquante",
    "aucun manque",
    "jamais incomplet",
    "non abime",
    "non abimee",
    "pas abime",
    "pas abimee",
    "jamais abime",
    "non casse",
    "pas casse",
    "aucune casse",
    "achat en lot",
    "achats en lot",
    "achat groupe",
    "en lot avec",
    "faire un lot",
    "possibilite de lot",
    "lot possible",
    "remise lot",
    "reduction lot",
    "reduction si lot",
    "pour un lot",
    "si lot",
    "envoi en lot",
    "colis en lot",
    # Other languages
    "nothing missing", "no missing", "not missing", "no pieces missing",
    "nichts fehlt", "fehlt nichts", "es fehlt nichts",
    "nessun pezzo mancante", "nessun mancante",
    "no falta nada", "no le falta nada", "no falta ninguna pieza",
    "niets ontbreekt", "er ontbreekt niets",
]

# Rejected anywhere in the text.
BANNED_PHRASES = [
    # Completeness
    "incomplet", "incomplete", "manque", "manquant", "manquante", "manquants", "manquantes",
    "il manque", "sans notice", "notice seule", "notice uniquement", "pour pieces",
    "a completer", "piece detachee", "pieces detachees",
    # Packaging
    "boite vide", "boite seule", "boite uniquement", "sans boite", "boite abimee", "boite abime",
    "boite ecrasee", "boite dechiree",
    # Not the real set
    "vrac", "en vrac", "custom", "customs", "moc", "compatible lego", "compatible avec lego",
    "type lego", "facon lego", "genre lego", "non officiel", "contrefacon", "lepin",
    "figurine seule", "figurines seules", "figurine uniquement", "minifig seule",
    "minifig uniquement", "minifigs seules", "que la figurine", "seulement la figurine",
    "seulement figurine", "sticker seul", "stickers seuls", "planche autocollant",
    # Box already opened
    "boite ouverte", "boite deja ouverte", "deja ouvert", "deja ouverte", "sachets ouverts",
    "sachet ouvert", "opened box", "box opened", "geoffnet",
    # Already built: not new, whatever condition the seller ticked
    "demonte", "demontee", "demontes", "deja monte", "deja montee", "deja construit",
    "monte une fois", "construit une fois", "assembled once", "built once", "zerlegt",
    "bereits aufgebaut",
    # Damaged
    "abime", "abimee", "abimes", "endommage", "endommagee", "casse", "cassee", "casses",
    "defectueux", "defectueuse",
    # Buyers and swaps, not sellers
    "je recherche", "je cherche", "echange uniquement",
    # English
    "missing", "empty box", "box only", "instructions only", "no box", "without box",
    "parts only", "damaged", "minifigures only", "bulk",
    # German
    "unvollstandig", "fehlt", "fehlen", "leerer karton", "nur karton", "ohne karton",
    "ohne ovp", "beschadigt", "nur figuren", "nur die figuren",
    # Italian
    "incompleto", "incompleta", "mancante", "mancanti", "scatola vuota", "senza scatola",
    "danneggiato", "solo minifigure",
    # Spanish
    "falta", "faltan", "caja vacia", "sin caja", "danado", "solo minifiguras",
    # Dutch
    "onvolledig", "ontbreekt", "lege doos", "zonder doos", "beschadigd",
]

# Rejected only in the title. In a description these words are too often innocent:
# "très recherché", "livré rapidement", "je vous montre", "copie de la facture",
# "comme le reste de ma collection".
BANNED_IN_TITLE = [
    "lot", "lots", "ma collection", "plusieurs sets", "sets lego", "recherche", "cherche",
    "copie", "replique", "jeu video", "jeux video", "nintendo", "playstation", "ps4", "ps5",
    "xbox", "switch", "wii", "porte-cle", "porte cle", "montre", "lampe", "livre", "puzzle",
    "magnet", "aimant", "mug", "t-shirt", "costume", "deguisement", "hs",
    # Minifigure-only listings, in several languages
    "minifig", "minifigs", "minifigure", "minifigures", "minifigur", "minifiguren", "figuren",
    "minifigura", "minifiguras", "minifigurine", "minifigurines", "keychain", "schlusselanhanger",
]

# Rejected in the title: minifigure codes (BrickLink "sw1138") and counts ("3x Lego ...").
BANNED_TITLE_PATTERNS = [
    re.compile(r"(?<![a-z0-9])sw\d{3,4}[a-z]?(?![a-z0-9])"),
    re.compile(r"(?<![a-z0-9])\d+ ?x (?:lego|mini|figur|personnage|clone|storm|trooper)"),
    # A title that starts with "Figurine ..." sells the figure, even if it quotes a set number.
    re.compile(r"^(?:lego )?(?:mini ?)?(?:figurines?|personnages?|figuren|figurine lego)(?![a-z])"),
]

# Rejected anywhere: phrasing that clearly describes a bulk lot.
BANNED_LOT_PATTERNS = [
    re.compile(
        r"(?<![a-z0-9])(?:gros |grand |petit |le |ce |un |vend |vends )?"
        r"lot de (?:\d+|lego|sets?|boites?|pieces?|briques?|figurines?)"
    ),
    re.compile(r"(?<![a-z0-9])(?:gros|grand|beau) lot(?![a-z0-9])"),
    re.compile(r"(?<![a-z0-9])\d+ (?:sets|boites) (?:lego|star wars)"),
]

_SAFE = [phrase_pattern(p) for p in SAFE_PHRASES]
_BANNED = [(p, phrase_pattern(p)) for p in BANNED_PHRASES]
_BANNED_TITLE = [(p, phrase_pattern(p)) for p in BANNED_IN_TITLE]


@dataclass(frozen=True)
class TextCheck:
    ok: bool
    hits: tuple[str, ...] = ()


def _strip_safe(text: str) -> str:
    for pattern in _SAFE:
        text = pattern.sub(" ", text)
    return text


_OPENED = re.compile(r"^(?:ouverte?s?|deballee?s?|depaquetee?s?)$")
_NEGATION = {"non", "pas", "jamais", "ni", "sans", "aucun", "aucune", "rien"}
_STILL = {"reste", "suis", "restons", "sommes"}  # "je reste ouvert" is about the price
_OFFER_NEXT = {"a", "aux", "au", "toute", "toutes"}  # "ouvert aux offres"


def opened_hits(norm_text: str) -> list[str]:
    """Words saying the box or its bags were opened, in any phrasing ("les 2 premiers
    sachets ont été ouverts", "boîte déballée"), but not "jamais ouvert" or "ouvert aux
    offres"."""
    words = re.findall(r"[a-z0-9]+", norm_text)
    hits = []
    for i, w in enumerate(words):
        if not _OPENED.match(w):
            continue
        before = set(words[max(0, i - 3):i])
        after = words[i + 1] if i + 1 < len(words) else ""
        if before & _NEGATION or before & _STILL or after in _OFFER_NEXT:
            continue
        hits.append(w)
    return hits


def check_text(
    title: str, description: str = "", extra_banned: list[str] | None = None,
    ignored: list[str] | None = None,
) -> TextCheck:
    """Return whether the listing text is free of scam/junk signals, and what was found.

    ``ignored`` switches off built-in words from BANNED_PHRASES and BANNED_IN_TITLE.
    """
    norm_title = _strip_safe(normalize(title))
    norm_all = _strip_safe(normalize(f"{title}\n{description}"))
    off = {normalize(w) for w in ignored or []}

    hits: list[str] = []
    for phrase, pattern in _BANNED:
        if phrase not in off and pattern.search(norm_all):
            hits.append(phrase)
    for phrase in extra_banned or []:
        if phrase.strip() and phrase_pattern(phrase).search(norm_all):
            hits.append(phrase)
    for phrase, pattern in _BANNED_TITLE:
        if phrase not in off and pattern.search(norm_title):
            hits.append(f"{phrase} (title)")
    for pattern in BANNED_LOT_PATTERNS:
        m = pattern.search(norm_all)
        if m:
            hits.append(m.group(0).strip())
    if "ouvert" not in off:
        hits.extend(f"{w} (opened)" for w in dict.fromkeys(opened_hits(norm_all)))
    for pattern in BANNED_TITLE_PATTERNS:
        m = pattern.search(norm_title)
        if m:
            hits.append(f"{m.group(0).strip()} (title)")

    return TextCheck(ok=not hits, hits=tuple(dict.fromkeys(hits)))
