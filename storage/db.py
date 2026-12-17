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
"""


def _conn() -> sqlite3.Connection:
    """Une connexion par thread (Tkinter + workers)."""
    conn = getattr(_local, "conn", None)
    if conn is None:
        os.makedirs(DB_DIR, exist_ok=True)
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
        "SELECT title, url, fmt, sha256, size, path, created_at "
        "FROM history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def clear_history() -> None:
    with _conn() as c:
        c.execute("DELETE FROM history")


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
