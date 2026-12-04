"""SQLite state: seen listings, price history per set, and decision events.

Replaces the v1 ``seen.json`` / ``stats.json`` files, which were rewritten in
full after every single listing and grew forever.
"""

from __future__ import annotations

import sqlite3
import statistics
import time
from dataclasses import dataclass
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS listings (
    platform TEXT NOT NULL,
    id TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    price REAL NOT NULL,
    set_id TEXT,
    status TEXT NOT NULL,
    reason TEXT,
    notified_price REAL,
    first_seen REAL NOT NULL,
    last_seen REAL NOT NULL,
    PRIMARY KEY (platform, id)
);
CREATE TABLE IF NOT EXISTS price_history (
    set_id TEXT NOT NULL,
    platform TEXT NOT NULL,
    listing_id TEXT NOT NULL,
    price REAL NOT NULL,
    observed_at REAL NOT NULL,
    UNIQUE (platform, listing_id, price)
);
CREATE INDEX IF NOT EXISTS idx_price_history_set ON price_history (set_id, observed_at);
CREATE TABLE IF NOT EXISTS events (
    ts REAL NOT NULL,
    platform TEXT NOT NULL,
    kind TEXT NOT NULL,
    reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_ts ON events (ts);
"""

DAY = 86_400


@dataclass(frozen=True)
class SeenListing:
    price: float
    status: str
    notified_price: float | None
    first_seen: float


class Store:
    def __init__(self, path: Path | str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def get(self, platform: str, listing_id: str) -> SeenListing | None:
        row = self.db.execute(
            "SELECT price, status, notified_price, first_seen FROM listings "
            "WHERE platform=? AND id=?",
            (platform, listing_id),
        ).fetchone()
        return SeenListing(*row) if row else None

    def upsert(
        self,
        *,
        platform: str,
        listing_id: str,
        title: str,
        url: str,
        price: float,
        set_id: str | None,
        status: str,
        reason: str | None,
        notified: bool,
    ) -> None:
        now = time.time()
        self.db.execute(
            """
            INSERT INTO listings (platform, id, title, url, price, set_id, status, reason,
                                  notified_price, first_seen, last_seen)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (platform, id) DO UPDATE SET
                title=excluded.title, url=excluded.url, price=excluded.price,
                set_id=COALESCE(excluded.set_id, listings.set_id),
                status=excluded.status, reason=excluded.reason,
                notified_price=COALESCE(excluded.notified_price, listings.notified_price),
                last_seen=excluded.last_seen
            """,
            (platform, listing_id, title, url, price, set_id, status, reason,
             price if notified else None, now, now),
        )
        self.db.commit()

    def record_price(self, set_id: str, platform: str, listing_id: str, price: float) -> None:
        self.db.execute(
            "INSERT OR IGNORE INTO price_history VALUES (?, ?, ?, ?, ?)",
            (set_id, platform, listing_id, price, time.time()),
        )
        self.db.commit()

    def market_median(
        self, set_id: str, window_days: int, exclude: tuple[str, str] | None = None
    ) -> tuple[float | None, int]:
        """Median asking price for a set over the window, one price per listing (latest)."""
        since = time.time() - window_days * DAY
        rows = self.db.execute(
            """
            SELECT platform, listing_id, price FROM price_history
            WHERE set_id=? AND observed_at>=? ORDER BY observed_at
            """,
            (set_id, since),
        ).fetchall()
        latest: dict[tuple[str, str], float] = {}
        for platform, listing_id, price in rows:
            latest[(platform, listing_id)] = price
        if exclude:
            latest.pop(exclude, None)
        prices = list(latest.values())
        if not prices:
            return None, 0
        return statistics.median(prices), len(prices)

    def record_event(self, platform: str, kind: str, reason: str | None = None) -> None:
        self.db.execute(
            "INSERT INTO events VALUES (?, ?, ?, ?)", (time.time(), platform, kind, reason)
        )
        self.db.commit()

    def stats(self, since_days: float = 1.0) -> dict:
        since = time.time() - since_days * DAY
        out: dict = {"by_platform": {}, "rejections": {}}
        for platform, kind, n in self.db.execute(
            "SELECT platform, kind, COUNT(*) FROM events WHERE ts>=? GROUP BY platform, kind",
            (since,),
        ):
            out["by_platform"].setdefault(platform, {})[kind] = n
        for reason, n in self.db.execute(
            """SELECT reason, COUNT(*) FROM events WHERE ts>=? AND kind='rejected'
               GROUP BY reason ORDER BY COUNT(*) DESC""",
            (since,),
        ):
            out["rejections"][reason] = n
        out["listings_tracked"] = self.db.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
        out["price_points"] = self.db.execute("SELECT COUNT(*) FROM price_history").fetchone()[0]
        return out

    def prune(self, keep_days: int = 120) -> None:
        cutoff = time.time() - keep_days * DAY
        self.db.execute("DELETE FROM listings WHERE last_seen<?", (cutoff,))
        self.db.execute("DELETE FROM price_history WHERE observed_at<?", (cutoff,))
        self.db.execute("DELETE FROM events WHERE ts<?", (cutoff,))
        self.db.commit()
