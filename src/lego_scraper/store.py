"""SQLite state: seen listings, price history per set, and decision events.

Replaces the v1 ``seen.json`` / ``stats.json`` files, which were rewritten in
full after every single listing and grew forever.
"""

from __future__ import annotations

import json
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
CREATE TABLE IF NOT EXISTS deals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    platform TEXT NOT NULL,
    listing_id TEXT NOT NULL,
    payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_deals_ts ON deals (ts);
CREATE TABLE IF NOT EXISTS market (
    set_id TEXT PRIMARY KEY,
    ts REAL NOT NULL,
    prices TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS shop (
    set_id TEXT PRIMARY KEY,
    ts REAL NOT NULL,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS blocked_sellers (
    url TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    platform TEXT NOT NULL,
    ts REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS deal_market (
    deal_id INTEGER PRIMARY KEY,
    payload TEXT NOT NULL
);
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
        had_deals = self.db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='deals'").fetchone()
        self.db.executescript(SCHEMA)
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(deals)")}
        for column in ("seen_at", "hidden_at", "fav_at"):
            if column not in columns:
                self.db.execute(f"ALTER TABLE deals ADD COLUMN {column} REAL")
        if "note" not in columns:
            self.db.execute("ALTER TABLE deals ADD COLUMN note TEXT")
        if not had_deals:
            self._backfill_deals()

    def close(self) -> None:
        self.db.close()

    def _backfill_deals(self) -> None:
        """Deals posted before the deals table existed: what the listings table remembers."""
        rows = self.db.execute(
            "SELECT platform, id, title, url, price, set_id, first_seen FROM listings "
            "WHERE notified_price IS NOT NULL ORDER BY first_seen"
        ).fetchall()
        for platform, listing_id, title, url, price, set_id, first_seen in rows:
            payload = {"accepted": True, "backfilled": True,
                       "set": {"id": set_id} if set_id else None,
                       "listing": {"platform": platform, "id": listing_id, "title": title,
                                   "url": url, "price": price}}
            self.db.execute(
                "INSERT INTO deals (ts, platform, listing_id, payload) VALUES (?, ?, ?, ?)",
                (first_seen, platform, listing_id, json.dumps(payload, ensure_ascii=False)))
        self.db.commit()

    def record_deal(self, platform: str, listing_id: str, payload: dict,
                    market: dict | None = None) -> int:
        """Save a deal for the site. ``market`` holds the listings used to price it."""
        cur = self.db.execute(
            "INSERT INTO deals (ts, platform, listing_id, payload) VALUES (?, ?, ?, ?)",
            (time.time(), platform, listing_id, json.dumps(payload, ensure_ascii=False)))
        if market is not None:
            self.db.execute("INSERT OR REPLACE INTO deal_market VALUES (?, ?)",
                            (cur.lastrowid, json.dumps(market, ensure_ascii=False)))
        self.db.commit()
        return cur.lastrowid

    def get_deal(self, deal_id: int) -> dict | None:
        row = self.db.execute("SELECT payload FROM deals WHERE id=?", (deal_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def get_state(self, key: str) -> str | None:
        row = self.db.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
        return row[0] if row else None

    def set_state(self, key: str, value: str | None) -> None:
        if value is None:
            self.db.execute("DELETE FROM state WHERE key=?", (key,))
        else:
            self.db.execute("INSERT OR REPLACE INTO state VALUES (?, ?)", (key, value))
        self.db.commit()

    @property
    def paused(self) -> bool:
        return self.get_state("paused") is not None

    def deal_market(self, deal_id: int) -> dict | None:
        row = self.db.execute("SELECT payload FROM deal_market WHERE deal_id=?",
                              (deal_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def recent_deals(self, limit: int = 100, after_id: int = 0) -> list[dict]:
        rows = self.db.execute(
            "SELECT id, ts, payload, seen_at, hidden_at, fav_at, note FROM deals WHERE id>? "
            "ORDER BY id DESC LIMIT ?",
            (after_id, limit),
        ).fetchall()
        return [{**json.loads(p), "id": i, "ts": ts, "seen": seen is not None,
                 "hidden": hidden is not None, "fav": fav is not None, "note": note or ""}
                for i, ts, p, seen, hidden, fav, note in rows]

    def set_note(self, deal_id: int, note: str) -> bool:
        """Your own note on a deal; an empty one removes it. False if the deal does not exist."""
        cur = self.db.execute("UPDATE deals SET note=? WHERE id=?",
                              (note.strip() or None, deal_id))
        self.db.commit()
        return cur.rowcount > 0

    def mark_deal(self, deal_id: int, *, seen: bool | None = None,
                  hidden: bool | None = None, fav: bool | None = None) -> bool:
        """Set or clear the seen / hidden flags of a deal. False if it does not exist."""
        sets, args = [], []
        for column, value in (("seen_at", seen), ("hidden_at", hidden), ("fav_at", fav)):
            if value is not None:
                sets.append(f"{column}=?")
                args.append(time.time() if value else None)
        if not sets:
            return True
        cur = self.db.execute(f"UPDATE deals SET {', '.join(sets)} WHERE id=?", (*args, deal_id))
        self.db.commit()
        return cur.rowcount > 0

    def delete_deals_before(self, ts: float) -> int:
        self.db.execute("DELETE FROM deal_market WHERE deal_id IN "
                        "(SELECT id FROM deals WHERE ts<?)", (ts,))
        cur = self.db.execute("DELETE FROM deals WHERE ts<?", (ts,))
        self.db.commit()
        return cur.rowcount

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

    def latest_prices(self, window_days: int) -> list[tuple[str, float]]:
        """(set_id, latest asking price) for every listing seen in the window."""
        since = time.time() - window_days * DAY
        latest: dict[tuple[str, str], tuple[str, float]] = {}
        for set_id, platform, listing_id, price in self.db.execute(
            "SELECT set_id, platform, listing_id, price FROM price_history "
            "WHERE observed_at>=? ORDER BY observed_at", (since,)
        ):
            latest[(platform, listing_id)] = (set_id, price)
        return list(latest.values())

    def get_market(self, set_id: str, max_age: float) -> dict[str, float] | None:
        """Comparable new listings of a set (listing id -> price), if searched recently."""
        row = self.db.execute("SELECT ts, prices FROM market WHERE set_id=?", (set_id,)).fetchone()
        if row is None or time.time() - row[0] > max_age:
            return None
        return json.loads(row[1])

    def save_market(self, set_id: str, prices: dict[str, float]) -> None:
        self.db.execute("INSERT OR REPLACE INTO market VALUES (?, ?, ?)",
                        (set_id, time.time(), json.dumps(prices)))
        self.db.commit()

    def get_shop(self, set_id: str, max_age: float) -> dict | None:
        """Live shop prices of a set (Avenue de la Brique), if read recently."""
        row = self.db.execute("SELECT ts, payload FROM shop WHERE set_id=?", (set_id,)).fetchone()
        if row is None or time.time() - row[0] > max_age:
            return None
        return json.loads(row[1])

    def save_shop(self, set_id: str, payload: dict) -> None:
        self.db.execute("INSERT OR REPLACE INTO shop VALUES (?, ?, ?)",
                        (set_id, time.time(), json.dumps(payload, ensure_ascii=False)))
        self.db.commit()

    def block_seller(self, url: str, name: str = "", platform: str = "") -> int:
        """Never show this seller again. Hides their deals already on the site; returns how many."""
        now = time.time()
        self.db.execute("INSERT OR REPLACE INTO blocked_sellers VALUES (?, ?, ?, ?)",
                        (url, name, platform, now))
        cur = self.db.execute(
            "UPDATE deals SET hidden_at=? WHERE hidden_at IS NULL "
            "AND json_extract(payload, '$.listing.seller_url')=?", (now, url))
        self.db.commit()
        return cur.rowcount

    def unblock_seller(self, url: str) -> bool:
        cur = self.db.execute("DELETE FROM blocked_sellers WHERE url=?", (url,))
        self.db.commit()
        return cur.rowcount > 0

    def is_blocked(self, url: str) -> bool:
        if not url:
            return False
        return self.db.execute("SELECT 1 FROM blocked_sellers WHERE url=?",
                               (url,)).fetchone() is not None

    def blocked_sellers(self) -> list[dict]:
        return [{"url": u, "name": n, "platform": p, "ts": t} for u, n, p, t in self.db.execute(
            "SELECT url, name, platform, ts FROM blocked_sellers ORDER BY ts DESC")]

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
        # Favourites are kept: the person chose to keep them.
        self.db.execute("DELETE FROM deal_market WHERE deal_id IN "
                        "(SELECT id FROM deals WHERE ts<? AND fav_at IS NULL AND note IS NULL)",
                        (cutoff,))
        self.db.execute("DELETE FROM deals WHERE ts<? AND fav_at IS NULL AND note IS NULL",
                        (cutoff,))
        self.db.commit()
