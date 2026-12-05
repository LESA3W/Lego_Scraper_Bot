"""Reference Lego set database and set-ID extraction.

A listing rarely says "set 75192" cleanly. It contains prices ("75 €"), piece
counts ("1351 pièces"), years ("2019"), phone numbers and postal codes that
collide with real set numbers (Paris postal codes are 75001-75020, so are early
Star Wars sets). Extraction therefore scores each candidate number and keeps
only plausible ones.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from lego_scraper.models import LegoSet, Match
from lego_scraper.text import normalize

_NUMBER = re.compile(r"(?<![\d.,])(\d{4,7})(?![\d.,]*\d)")
_AFTER_PRICE = re.compile(r"^\s?(?:€|e\b|eur\b|euros?\b|\$)")
_AFTER_PIECES = re.compile(r"^\s?(?:pieces?|pcs|pces?|pc\b|elements?|briques?|bricks?|pieces)")
_BEFORE_PREFIX = re.compile(
    r"(?:lego|set|ref|reference|n°|no|numero|num|#|modele|boite)\s*[:.]?\s*$"
)
_BEFORE_PHONE_OR_ZIP = re.compile(
    r"(?:tel|telephone|cp|code postal|\+33|0[1-9](?:[ .]?\d\d){1,3})\s*[:.]?\s*$"
)
_TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

_STOPWORDS = {
    "lego", "star", "wars", "the", "and", "with", "set", "pack", "of", "de", "du", "le", "la",
    "les", "des", "et", "avec", "pour", "en", "un", "une", "p",
}


@dataclass(frozen=True)
class _Candidate:
    set_id: str
    in_title: bool
    prefixed: bool
    name_hits: int

    @property
    def plausible(self) -> bool:
        return self.in_title or self.prefixed or self.name_hits >= 1

    @property
    def score(self) -> float:
        return 3 * self.in_title + 2 * self.prefixed + min(self.name_hits, 3)


class LegoCatalog:
    def __init__(self, sets: dict[str, LegoSet]):
        self.sets = sets
        self._name_tokens = {sid: _significant_tokens(s) for sid, s in sets.items()}

    @classmethod
    def load(cls, path: Path) -> LegoCatalog:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        sets: dict[str, LegoSet] = {}
        for sid, entry in raw.items():
            price = entry.get("price_ref")
            sets[str(sid)] = LegoSet(
                id=str(sid),
                name=entry.get("name") or f"Set {sid}",
                retail_price=float(price) if price else None,
                link=entry.get("original-link"),
                keywords=tuple(entry.get("keywords") or ()),
                theme=entry.get("theme") or "Star Wars",
            )
        return cls(sets)

    def __len__(self) -> int:
        return len(self.sets)

    def get(self, set_id: str) -> LegoSet | None:
        return self.sets.get(set_id)

    def find_matches(self, title: str, description: str = "") -> list[Match]:
        """Return plausible set matches, best first."""
        norm_title = normalize(title)
        norm_text = f"{norm_title}\n{normalize(description)}"
        text_tokens = set(_TOKEN.findall(norm_text))

        candidates: dict[str, _Candidate] = {}
        for m in _NUMBER.finditer(norm_text):
            number = m.group(1)
            if number not in self.sets:
                continue
            before = norm_text[max(0, m.start() - 20): m.start()]
            after = norm_text[m.end(): m.end() + 12]
            if _AFTER_PRICE.match(after) or _AFTER_PIECES.match(after):
                continue
            if _BEFORE_PHONE_OR_ZIP.search(before):
                continue
            cand = _Candidate(
                set_id=number,
                in_title=m.start() < len(norm_title),
                prefixed=bool(_BEFORE_PREFIX.search(before)),
                name_hits=len(self._name_tokens[number] & text_tokens),
            )
            best = candidates.get(number)
            if best is None or cand.score > best.score:
                candidates[number] = cand

        plausible = sorted(
            (c for c in candidates.values() if c.plausible), key=lambda c: c.score, reverse=True
        )
        ambiguous = len(plausible) > 1
        return [
            Match(set=self.sets[c.set_id], score=c.score, ambiguous=ambiguous) for c in plausible
        ]


def _significant_tokens(lego_set: LegoSet) -> set[str]:
    """Tokens that identify a set: English name, keywords and the French link slug."""
    sources = [lego_set.name, *lego_set.keywords]
    if lego_set.link:
        slug = lego_set.link.rstrip("/").split("/")
        sources.extend(part.replace("-", " ") for part in slug[-2:])
    tokens: set[str] = set()
    for src in sources:
        for tok in _TOKEN.findall(normalize(src)):
            for piece in {tok, *tok.split("-")}:
                if len(piece) >= 3 and not piece.isdigit() and piece not in _STOPWORDS:
                    tokens.add(piece)
    return tokens
