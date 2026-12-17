# -*- coding: utf-8 -*-
"""
Johnson Download — storage/db.py
Persistance SQLite (cahier des charges §5.4 Download Memory, §9 confidentialité).
Tout reste local : %APPDATA%/JohnsonDownload/johnson.db

Tables :
- history      : téléchargements terminés (Download Passport allégé)
- queue        : file d'attente (survit à la fermeture de l'app)
- prefs        : préférences (dossier, thème, langue...)
Migration non destructive : l'app existante continue de fonctionner.
"""
from __future__ import annotations

import os
import sqlite3
import threading

DB_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                      "JohnsonDownload")
# Tests : JD_DB_DIR permet d'isoler complètement la base (jamais la vraie)
if os.environ.get("JD_DB_DIR"):
    DB_DIR = os.environ["JD_DB_DIR"]
DB_PATH = os.path.join(DB_DIR, "johnson.db")

_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS history (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    title     TEXT NOT NULL,
    url       TEXT,
    fmt       TEXT,
    sha256    TEXT,
    size      INTEGER,
    path      TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);
CREATE TABLE IF NOT EXISTS queue (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    url   TEXT NOT NULL,
    fmt   TEXT,
    title TEXT
);
CREATE TABLE IF NOT EXISTS prefs (
    key   TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS events (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    history_id INTEGER,
    kind      TEXT,
    detail    TEXT,
    at        TEXT DEFAULT (datetime('now', 'localtime'))
);
CREATE TABLE IF NOT EXISTS collections (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS collection_items (
    coll_id INTEGER,
    history_id INTEGER
);
"""


def _conn() -> sqlite3.Connection:
    """Une connexion par thread (Tkinter + workers), rouverte si fermée."""
    conn = getattr(_local, "conn", None)
    if conn is None:
        os.makedirs(DB_DIR, exist_ok=True)
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.executescript(SCHEMA)
        _local.conn = conn
    try:
        conn.execute("SELECT 1")
    except sqlite3.ProgrammingError:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.executescript(SCHEMA)
        _local.conn = conn
    return conn


# ----------------------------------------------------------------- Historique
def add_history(title: str, url: str = "", fmt: str = "",
                sha256: str = "", size: int = 0, path: str = "") -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO history (title, url, fmt, sha256, size, path) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (title, url, fmt, sha256, size, path))
        # garder 200 entrées max
        c.execute("DELETE FROM history WHERE id NOT IN "
                  "(SELECT id FROM history ORDER BY id DESC LIMIT 200)")


def get_history(limit: int = 200) -> list[dict]:
    rows = _conn().execute(
        "SELECT id, title, url, fmt, sha256, size, path, created_at "
        "FROM history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def clear_history() -> None:
    with _conn() as c:
        c.execute("DELETE FROM history")


# ------------------------------------------------ Download Passport & Timeline
def add_event(history_id: int, kind: str, detail: str = "") -> None:
    """Download Timeline (CDC §7.B) : ajout / pause / reprise / sha / finalisé."""
    with _conn() as c:
        c.execute("INSERT INTO events (history_id, kind, detail) VALUES (?, ?, ?)",
                  (history_id, kind, detail))


def get_passport(title: str) -> dict | None:
    """Download Passport (CDC §7.A) : fiche complète d'un téléchargement."""
    row = _conn().execute(
        "SELECT * FROM history WHERE title = ? ORDER BY id DESC LIMIT 1",
        (title,)).fetchone()
    if not row:
        return None
    passport = dict(row)
    passport["events"] = [dict(e) for e in _conn().execute(
        "SELECT kind, detail, at FROM events WHERE history_id = ? ORDER BY id",
        (row["id"],)).fetchall()]
    return passport


# ------------------------------------------------------- Download Collections
def list_collections() -> list[str]:
    rows = _conn().execute("SELECT name FROM collections ORDER BY name").fetchall()
    return [r["name"] for r in rows]


def create_collection(name: str) -> None:
    with _conn() as c:
        c.execute("INSERT OR IGNORE INTO collections (name) VALUES (?)", (name,))


def add_to_collection(coll: str, history_title: str) -> None:
    with _conn() as c:
        coll_id = c.execute("SELECT id FROM collections WHERE name = ?",
                            (coll,)).fetchone()
        h = c.execute("SELECT id FROM history WHERE title = ? ORDER BY id DESC "
                      "LIMIT 1", (history_title,)).fetchone()
        if coll_id and h:
            c.execute("INSERT OR IGNORE INTO collection_items (coll_id, history_id) "
                      "VALUES (?, ?)", (coll_id["id"], h["id"]))


def collection_items(coll: str) -> list[dict]:
    rows = _conn().execute(
        "SELECT h.title, h.fmt, h.size, h.sha256 FROM collection_items ci "
        "JOIN collections co ON co.id = ci.coll_id "
        "JOIN history h ON h.id = ci.history_id WHERE co.name = ?", (coll,)
    ).fetchall()
    return [dict(r) for r in rows]


# ----------------------------------------------------------------- File
def add_queue(url: str, fmt: str, title: str = "") -> None:
    with _conn() as c:
        c.execute("INSERT INTO queue (url, fmt, title) VALUES (?, ?, ?)",
                  (url, fmt, title))


def get_queue() -> list[dict]:
    rows = _conn().execute(
        "SELECT id, url, fmt, title FROM queue ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def remove_queue(qid: int) -> None:
    with _conn() as c:
        c.execute("DELETE FROM queue WHERE id = ?", (qid,))


def clear_queue() -> None:
    with _conn() as c:
        c.execute("DELETE FROM queue")


# ----------------------------------------------------------------- Préférences
def set_pref(key: str, value: str) -> None:
    with _conn() as c:
        c.execute("INSERT INTO prefs (key, value) VALUES (?, ?) "
                  "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                  (key, value))


def get_pref(key: str, default: str = "") -> str:
    row = _conn().execute("SELECT value FROM prefs WHERE key = ?",
                          (key,)).fetchone()
    return row["value"] if row else default
