"""Local SQLite persistence for DeutschFlow.

Everything lives in ``data/deutschflow.db`` so the app works on Streamlit
Community Cloud's ephemeral filesystem too (with graceful degradation when
the directory is read-only). No external database or account is required.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "deutschflow.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cards (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_id  TEXT NOT NULL,
    front        TEXT NOT NULL,
    back         TEXT NOT NULL,
    example      TEXT,
    ease         REAL    NOT NULL DEFAULT 2.5,
    interval     INTEGER NOT NULL DEFAULT 0,
    repetitions  INTEGER NOT NULL DEFAULT 0,
    due          TEXT    NOT NULL,
    created      TEXT    NOT NULL,
    UNIQUE (scenario_id, front)
);
CREATE TABLE IF NOT EXISTS progress (
    scenario_id    TEXT NOT NULL,
    skill          TEXT NOT NULL,
    attempts       INTEGER NOT NULL DEFAULT 0,
    best_score     REAL    NOT NULL DEFAULT 0,
    completed      INTEGER NOT NULL DEFAULT 0,
    last_practiced TEXT,
    PRIMARY KEY (scenario_id, skill)
);
CREATE TABLE IF NOT EXISTS events (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    day    TEXT NOT NULL,
    kind   TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    xp     INTEGER NOT NULL DEFAULT 0,
    at     TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS events_once
    ON events(kind, detail);
"""


def _db_ready() -> bool:
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        return True
    except OSError:
        return False


@contextmanager
def connect():
    """Yield a SQLite connection, or ``None`` when persistence is unavailable."""
    if not _db_ready():
        yield None
        return
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        if conn is not None:
            conn.executescript(SCHEMA)


# --------------------------------------------------------------------------
# Profile
# --------------------------------------------------------------------------
def get_profile(key: str, default: str = "") -> str:
    with connect() as conn:
        if conn is None:
            return default
        row = conn.execute("SELECT value FROM profile WHERE key = ?", (key,)).fetchone()
        return str(row["value"]) if row else default


def set_profile(key: str, value: str) -> None:
    with connect() as conn:
        if conn is None:
            return
        conn.execute(
            "INSERT INTO profile(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )


def reset_all() -> None:
    """Clear learner data (used by the demo reset button)."""
    with connect() as conn:
        if conn is None:
            return
        for table in ("events", "cards", "progress", "profile"):
            conn.execute(f"DELETE FROM {table}")


# --------------------------------------------------------------------------
# XP, events and streak
# --------------------------------------------------------------------------
def award_once(kind: str, detail: str, xp: int, label: str = "") -> bool:
    """Award XP only the first time ``(kind, detail)`` occurs.

    Returns True when the reward was actually granted.
    """
    with connect() as conn:
        if conn is None:
            return False
        exists = conn.execute(
            "SELECT 1 FROM events WHERE kind = ? AND detail = ?", (kind, detail)
        ).fetchone()
        if exists:
            return False
        now = datetime.now()
        conn.execute(
            "INSERT INTO events(day, kind, detail, xp, at) VALUES (?, ?, ?, ?, ?)",
            (now.date().isoformat(), kind, detail, int(xp), label or now.isoformat(timespec="seconds")),
        )
        return True


def add_xp(xp: int, kind: str, detail: str) -> None:
    """Add XP without uniqueness constraints (for repeatable practice)."""
    with connect() as conn:
        if conn is None:
            return
        now = datetime.now()
        conn.execute(
            "INSERT INTO events(day, kind, detail, xp, at) VALUES (?, ?, ?, ?, ?)",
            (now.date().isoformat(), kind, detail, int(xp), now.isoformat(timespec="seconds")),
        )


def get_total_xp() -> int:
    with connect() as conn:
        if conn is None:
            return 0
        row = conn.execute("SELECT COALESCE(SUM(xp), 0) AS total FROM events").fetchone()
        return int(row["total"])


def get_streak() -> int:
    """Count consecutive active days ending today (or yesterday)."""
    with connect() as conn:
        if conn is None:
            return 0
        rows = conn.execute(
            "SELECT DISTINCT day FROM events ORDER BY day DESC"
        ).fetchall()
    if not rows:
        return 0
    days = [date.fromisoformat(r["day"]) for r in rows]
    today = date.today()
    if days[0] == today:
        cursor = today
    elif days[0] == today - timedelta(days=1):
        cursor = today - timedelta(days=1)
    else:
        return 0
    streak = 0
    available = set(days)
    while cursor in available:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def get_recent_events(limit: int = 8) -> list[dict[str, Any]]:
    with connect() as conn:
        if conn is None:
            return []
        rows = conn.execute(
            "SELECT day, kind, detail, xp FROM events ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


# --------------------------------------------------------------------------
# Progress
# --------------------------------------------------------------------------
def update_progress(scenario_id: str, skill: str, score: float, completed: bool = False) -> None:
    with connect() as conn:
        if conn is None:
            return
        conn.execute(
            """
            INSERT INTO progress(scenario_id, skill, attempts, best_score, completed, last_practiced)
            VALUES (?, ?, 1, ?, ?, ?)
            ON CONFLICT(scenario_id, skill) DO UPDATE SET
                attempts = attempts + 1,
                best_score = MAX(best_score, excluded.best_score),
                completed = MAX(completed, excluded.completed),
                last_practiced = excluded.last_practiced
            """,
            (scenario_id, skill, float(score), 1 if completed else 0, date.today().isoformat()),
        )


def get_progress() -> list[dict[str, Any]]:
    with connect() as conn:
        if conn is None:
            return []
        rows = conn.execute("SELECT * FROM progress ORDER BY scenario_id, skill").fetchall()
    return [dict(r) for r in rows]


def completed_scenarios() -> set[str]:
    with connect() as conn:
        if conn is None:
            return set()
        rows = conn.execute(
            "SELECT DISTINCT scenario_id FROM progress WHERE completed = 1"
        ).fetchall()
    return {str(r["scenario_id"]) for r in rows}


# --------------------------------------------------------------------------
# Spaced-repetition cards
# --------------------------------------------------------------------------
def add_card(scenario_id: str, front: str, back: str, example: str = "") -> bool:
    """Insert a card if it does not exist yet. Returns True when inserted."""
    with connect() as conn:
        if conn is None:
            return False
        exists = conn.execute(
            "SELECT 1 FROM cards WHERE scenario_id = ? AND front = ?", (scenario_id, front)
        ).fetchone()
        if exists:
            return False
        today = date.today().isoformat()
        conn.execute(
            "INSERT INTO cards(scenario_id, front, back, example, due, created) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (scenario_id, front, back, example, today, today),
        )
        return True


def seed_cards(scenario: dict[str, Any]) -> int:
    """Add all survival vocabulary of a scenario. Returns number of new cards."""
    count = 0
    for item in scenario["vocab"]:
        if add_card(scenario["id"], item["de"], item["en"], item.get("example", "")):
            count += 1
    return count


def get_due_cards(limit: int = 30) -> list[dict[str, Any]]:
    with connect() as conn:
        if conn is None:
            return []
        rows = conn.execute(
            "SELECT * FROM cards WHERE due <= ? ORDER BY due, id LIMIT ?",
            (date.today().isoformat(), limit),
        ).fetchall()
    return [dict(r) for r in rows]


def update_card(card_id: int, ease: float, interval: int, repetitions: int, due: str) -> None:
    with connect() as conn:
        if conn is None:
            return
        conn.execute(
            "UPDATE cards SET ease = ?, interval = ?, repetitions = ?, due = ? WHERE id = ?",
            (ease, interval, repetitions, due, card_id),
        )


def card_stats() -> dict[str, int]:
    with connect() as conn:
        if conn is None:
            return {"total": 0, "due": 0, "mastered": 0}
        today = date.today().isoformat()
        total = conn.execute("SELECT COUNT(*) AS n FROM cards").fetchone()["n"]
        due = conn.execute("SELECT COUNT(*) AS n FROM cards WHERE due <= ?", (today,)).fetchone()["n"]
        mastered = conn.execute("SELECT COUNT(*) AS n FROM cards WHERE repetitions >= 3").fetchone()["n"]
    return {"total": int(total), "due": int(due), "mastered": int(mastered)}
