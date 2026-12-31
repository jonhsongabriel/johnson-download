# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/limits.py
Limites de la version gratuite vs Pro (cohérentes avec la v2.x).
- logiciel (Software) : catalogue local + résultats EN LIGNE
- le compteur se remet à zéro chaque jour (fichier daté dans APPDATA)
- Pro = illimité (clé signée, licensing.py)
"""
import datetime
import json
import os

APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                       "JohnsonDownload")
USAGE_FILE = os.path.join(APP_DIR, "free_usage.json")

# --- Limites de la version gratuite
FREE_SOFT_DAILY = 3        # téléchargements de logiciels / jour
FREE_ONLINE_DAILY = 5      # recherches EN LIGNE / jour (au-delà : catalogue local)
FREE_QUEUE = 3             # téléchargements médias simultanés/en file (comme v2.x)

PRO_UPGRADE_MSG = (
    "Passez à Pro (paiement unique, licence à vie) :\n"
    "• Téléchargements de logiciels ILLIMITÉS\n"
    "• Recherche en ligne ILLIMITÉE\n"
    "• File d'attente illimitée + 3 téléchargements en parallèle\n"
    "• Qualité 4K et MP3 320 kbps\n"
    "MVola / Orange Money : 034 37 371 79")


def _today():
    return datetime.date.today().isoformat()


def _load():
    try:
        with open(USAGE_FILE, encoding="utf-8") as f:
            data = json.load(f)
        if data.get("day") != _today():
            return {"day": _today(), "soft": 0, "online": 0}
        data.setdefault("soft", 0)
        data.setdefault("online", 0)
        return data
    except (OSError, ValueError):
        return {"day": _today(), "soft": 0, "online": 0}


def _save(data):
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        with open(USAGE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass


def _is_pro():
    try:
        import licensing
        return bool(licensing.is_pro())
    except Exception:
        return False


# ------------------------------------------------------------------ logiciels
def soft_left():
    """Nombre de téléchargements de logiciels restants aujourd'hui (gratuit)."""
    if _is_pro():
        return 999
    return max(0, FREE_SOFT_DAILY - _load()["soft"])


def soft_consume():
    """Consomme 1 téléchargement de logiciel (gratuit uniquement)."""
    if _is_pro():
        return True
    d = _load()
    d["soft"] += 1
    _save(d)
    return True


def soft_blocked():
    """True si la limite gratuite est atteinte."""
    return soft_left() <= 0


# ------------------------------------------------------------- recherche en ligne
def online_left():
    if _is_pro():
        return 999
    return max(0, FREE_ONLINE_DAILY - _load()["online"])


def online_consume():
    if _is_pro():
        return True
    d = _load()
    d["online"] += 1
    _save(d)
    return True


def online_blocked():
    return online_left() <= 0
