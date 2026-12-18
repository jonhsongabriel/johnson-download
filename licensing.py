# -*- coding: utf-8 -*-
"""Licence Johnson Download Pro — vérification hors ligne (signature Ed25519).

Une clé = « JD1- » + charge utile signée. Seul le propriétaire du projet détient la
clé privée (tools/make_license.py) ; l'application ne contient que la clé PUBLIQUE.
"""
import base64
import json
import os

try:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    HAS_CRYPTO = True
except ImportError:  # pip install cryptography
    HAS_CRYPTO = False

# Rempli automatiquement par :  python tools/make_license.py init
PUBLIC_KEY_B64 = "4aUbfoP4NXg2FI1STQLdfH9qg-tBj4Cos6VvOaIYMSY"
PREFIX = "JD1-"

_cache = {"checked": False, "payload": None}


def _b64d(text):
    text = text.strip()
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def license_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, "JohnsonDownload", "license.key")


def verify_license(key):
    """Retourne la charge utile (dict) si la clé est authentique, sinon None."""
    if not HAS_CRYPTO or not key:
        return None
    try:
        key = "".join(key.split())
        if not key.startswith(PREFIX) or "." not in key:
            return None
        body, sig = key[len(PREFIX):].split(".", 1)
        public = Ed25519PublicKey.from_public_bytes(_b64d(PUBLIC_KEY_B64))
        public.verify(_b64d(sig), _b64d(body))
        payload = json.loads(_b64d(body).decode("utf-8"))
        return payload if payload.get("p") == "pro" else None
    except (InvalidSignature, ValueError, KeyError, TypeError):
        return None
    except Exception:
        return None


def save_license(key):
    """Vérifie puis enregistre la clé. Retourne la charge utile ou None."""
    payload = verify_license(key)
    if payload is None:
        return None
    path = license_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(key.split()))
    _cache["checked"], _cache["payload"] = True, payload
    return payload


def license_info():
    """Charge utile de la licence enregistrée (ou None)."""
    if not _cache["checked"]:
        payload = None
        try:
            with open(license_path(), encoding="utf-8") as f:
                payload = verify_license(f.read())
        except OSError:
            pass
        _cache["checked"], _cache["payload"] = True, payload
    return _cache["payload"]


def is_pro():
    return license_info() is not None
