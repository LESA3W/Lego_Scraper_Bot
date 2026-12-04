"""Text normalization helpers.

Listings are written in French with inconsistent accents and casing
("boîte abîmée", "BOITE ABIMEE"). Everything is matched on a normalized form:
lowercase, accents stripped, whitespace collapsed.
"""

from __future__ import annotations

import re
import unicodedata

_WS = re.compile(r"\s+")


def normalize(text: str) -> str:
    """Lowercase, strip accents and collapse whitespace."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    stripped = stripped.replace("’", "'").replace("œ", "oe")
    return _WS.sub(" ", stripped.casefold()).strip()


def phrase_pattern(phrase: str) -> re.Pattern[str]:
    """Compile a whole-word pattern for an already normalized phrase.

    ``lot`` matches "un lot de" but not "Lothal", "pilot" or "complot".
    Internal spaces match any run of whitespace or hyphens.
    """
    parts = [re.escape(p) for p in normalize(phrase).split(" ") if p]
    body = r"[\s\-]+".join(parts)
    return re.compile(rf"(?<![a-z0-9]){body}(?![a-z0-9])")
