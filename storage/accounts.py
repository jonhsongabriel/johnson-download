# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — storage/accounts.py
Comptes utilisateurs LOCAUX (aucun serveur : les données restent sur le PC).
- Mot de passe jamais stocké en clair : hachage PBKDF2-SHA256 (200 000 itérations)
- SQLite, table séparée des autres données (aucune migration destructive)
"""
import hashlib
import os
import secrets
import sqlite3

DB_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                      "JohnsonDownload")
DB_PATH = os.path.join(DB_DIR, "accounts.db")
ITERATIONS = 200_000


def _connect():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        salt TEXT NOT NULL,
        hash TEXT NOT NULL,
        created_at TEXT DEFAULT (datetime('now'))
    )""")
    return conn


def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt), ITERATIONS).hex()


def create_account(username: str, password: str):
    """Crée un compte. Retourne (True, None) ou (False, message)."""
    username = (username or "").strip()
    if len(username) < 3:
        return False, "Le nom doit faire au moins 3 caractères."
    if len(password or "") < 4:
        return False, "Le mot de passe doit faire au moins 4 caractères."
    try:
        conn = _connect()
        salt = secrets.token_hex(16)
        conn.execute("INSERT INTO accounts (username, salt, hash) VALUES (?,?,?)",
                     (username, salt, _hash(password, salt)))
        conn.commit()
        conn.close()
        return True, None
    except sqlite3.IntegrityError:
        return False, f"Le nom « {username} » est déjà pris."
    except Exception as e:
        return False, f"Erreur : {e}"


def login(username: str, password: str):
    """Vérifie les identifiants. Retourne (True, None) ou (False, message)."""
    try:
        conn = _connect()
        cur = conn.execute("SELECT salt, hash FROM accounts WHERE username=?",
                           ((username or "").strip(),))
        row = cur.fetchone()
        conn.close()
        if not row:
            return False, "Aucun compte à ce nom — créez-en un."
        salt, expected = row
        if secrets.compare_digest(_hash(password or "", salt), expected):
            return True, None
        return False, "Mot de passe incorrect."
    except Exception as e:
        return False, f"Erreur : {e}"


def current_user():
    """Nom du dernier utilisateur connecté (session locale), ou None."""
    try:
        with open(os.path.join(DB_DIR, "session.txt"), encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None
