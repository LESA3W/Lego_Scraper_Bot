"""Refresh the reference catalog from Avenue de la Brique, the French Lego price comparator.

One page per theme lists every set with its product link and its lowest current
price ("à partir de"). That price is the right reference for a reseller: for a set
still on sale it is the best shop price, for a retired set it is what it sells for
now. Existing sets keep their name and keywords; new sets are added.
"""

from __future__ import annotations

import html
import json
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path

import httpx

from lego_scraper import __version__

log = logging.getLogger("catalog")

# (theme shown on the site, list page). A set listed in two themes gets the first one.
THEMES = (
    ("Star Wars", "https://www.avenuedelabrique.com/tous-les-lego-star-wars/c29"),
    ("Harry Potter", "https://www.avenuedelabrique.com/tous-les-lego-harry-potter/c57"),
    ("Ideas", "https://www.avenuedelabrique.com/tous-les-lego-ideas/c14"),
    ("Botanicals", "https://www.avenuedelabrique.com/tous-les-lego-botanicals/c103"),
    ("Ninjago", "https://www.avenuedelabrique.com/tous-les-lego-ninjago/c24"),
    ("Technic", "https://www.avenuedelabrique.com/tous-les-lego-technic/c30"),
    ("Icons", "https://www.avenuedelabrique.com/tous-les-lego-modular-buildings-collection/c96"),
    # Last: Icons also lists many Star Wars, Ideas and Botanicals sets.
    ("Icons", "https://www.avenuedelabrique.com/tous-les-lego-icons/c95"),
)
LIST_URL = THEMES[0][1]
BASE_URL = "https://www.avenuedelabrique.com"
USER_AGENT = f"lego-scraper-bot/{__version__} (+https://github.com/lesa3w/Lego_Scraper_Bot)"
MAX_AGE_DAYS = 7

_ITEM = re.compile(r'<li class="lprod">(.*?)</li>', re.S)
_LINK = re.compile(r'href="([^"]*/lego-[a-z0-9-]+/(\d+)-[^"]*/p\d+)"')  # BrickHeadz too
_LIB = re.compile(r'<span class="lprod-lib">\s*<strong>[^<]*</strong>(.*?)</span>', re.S)
_EN = re.compile(r"<em>(.*?)</em>", re.S)
_PRICE = re.compile(r'class="lprod-prix">[^<]*<span>([\d\s.,]+)')


@dataclass(frozen=True)
class ListedSet:
    id: str
    link: str
    name_fr: str
    name_en: str
    price: float | None


def _clean(text: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def decode(body: bytes) -> str:
    """UTF-8, with a Windows-1252 fallback for the odd page."""
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        return body.decode("cp1252", errors="replace")


def parse_list_page(page: str) -> list[ListedSet]:
    out: dict[str, ListedSet] = {}
    for block in _ITEM.findall(page):
        link = _LINK.search(block)
        if not link:
            continue
        url, sid = link.group(1), link.group(2)
        lib = _LIB.search(block)
        en_match = _EN.search(lib.group(1)) if lib else None
        name_en = _clean(en_match.group(1)) if en_match else ""
        name_fr = _clean(_EN.sub("", lib.group(1))) if lib else ""
        price_match = _PRICE.search(block)
        price = None
        if price_match:
            raw = re.sub(r"\s", "", price_match.group(1)).replace(",", ".")
            try:
                price = float(raw)
            except ValueError:
                price = None
        out.setdefault(sid, ListedSet(
            id=sid, link=url if url.startswith("http") else BASE_URL + url,
            name_fr=name_fr, name_en=name_en or name_fr, price=price,
        ))
    return list(out.values())


@dataclass
class RefreshReport:
    listed: int = 0
    updated: int = 0
    added: int = 0
    unchanged: int = 0

    def summary(self) -> str:
        return (f"{self.listed} sets listed: {self.updated} prices updated, {self.added} new sets, "
                f"{self.unchanged} unchanged")


def merge(catalog: dict, listed: list[ListedSet], theme: str = "Star Wars",
          report: RefreshReport | None = None, done: set[str] | None = None) -> RefreshReport:
    """Update ``catalog`` (the legos.json mapping) in place.

    ``done`` holds the sets already merged in this refresh (from an earlier theme).
    """
    report = report or RefreshReport()
    done = set() if done is None else done
    for s in listed:
        if s.id in done:
            continue
        done.add(s.id)
        report.listed += 1
        entry = catalog.get(s.id)
        if entry is None:
            catalog[s.id] = {
                "name": s.name_en,
                "theme": theme,
                "original-link": s.link,
                "price_ref": s.price,
                "keywords": [w for w in ("lego", s.id, s.name_fr.lower()) if w],
            }
            report.added += 1
            continue
        changed = False
        if entry.get("theme") != theme:
            entry["theme"] = theme
            changed = True
        if s.price is not None and entry.get("price_ref") != s.price:
            entry["price_ref"] = s.price
            changed = True
        if s.link and entry.get("original-link") != s.link:
            entry["original-link"] = s.link
            changed = True
        if changed:
            report.updated += 1
        else:
            report.unchanged += 1
    return report


def refresh_catalog(path: Path, timeout: float = 60.0) -> RefreshReport:
    """Download every theme page and rewrite ``path``. Raises on network or parsing failure,
    before writing anything."""
    pages: list[tuple[str, list[ListedSet]]] = []
    with httpx.Client(headers={"User-Agent": USER_AGENT, "Accept-Language": "fr-FR"},
                      timeout=timeout, follow_redirects=True) as client:
        for i, (theme, url) in enumerate(THEMES):
            if i:
                time.sleep(2)  # one page every couple of seconds, once a week
            r = client.get(url)
            r.raise_for_status()
            listed = parse_list_page(decode(r.content))
            if len(listed) < 10:  # the page layout changed: do not wipe anything
                raise ValueError(f"only {len(listed)} sets parsed from {url}, layout changed?")
            pages.append((theme, listed))
    path = Path(path)
    catalog = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    report, done = RefreshReport(), set()
    for theme, listed in pages:
        merge(catalog, listed, theme, report, done)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(catalog, ensure_ascii=False, indent=4), encoding="utf-8")
    tmp.replace(path)
    log.info("Catalog refreshed from Avenue de la Brique: %s", report.summary())
    return report


def is_stale(path: Path, max_age_days: float = MAX_AGE_DAYS) -> bool:
    path = Path(path)
    return not path.exists() or time.time() - path.stat().st_mtime > max_age_days * 86_400
