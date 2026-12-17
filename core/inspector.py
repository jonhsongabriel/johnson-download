# -*- coding: utf-8 -*-
"""
Johnson Download — core/inspector.py
Link Inspector (CDC §5.2) : analyse un lien AVANT téléchargement.
Renvoie une fiche : domaine, protocole, type annoncé, taille, redirections,
état, avertissements de sécurité. HTTPS/TLS jamais désactivé.
"""
from __future__ import annotations

import requests
from urllib.parse import urlparse

from core.security import SecurityError, validate_url

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Types MIME -> catégorie lisible
MIME_KINDS = {
    "video/": "Vidéo", "audio/": "Audio", "image/": "Image",
    "application/pdf": "Document PDF", "application/zip": "Archive ZIP",
    "application/x-7z-compressed": "Archive 7z", "application/x-rar": "Archive RAR",
    "application/octet-stream": "Fichier binaire", "text/html": "Page web",
    "application/json": "Données JSON", "text/plain": "Texte",
}


def inspect_url(url: str, timeout: int = 15) -> dict:
    """
    Analyse un lien sans le télécharger (requête HEAD, GET en repli).
    Renvoie un dict neutre — ne juge pas de la « sûreté » d'un lien :
    accessible ≠ sûr (CDC §5.2).
    """
    info = {"url": url, "ok": False, "warnings": [], "domain": "",
            "protocol": "", "content_type": "", "kind": "",
            "filename": "", "size": 0, "redirects": 0,
            "final_url": "", "error": ""}

    try:
        url = validate_url(url)          # sécurité anti-SSRF d'abord
    except SecurityError as e:
        info["error"] = f"Refusé par la sécurité : {e}"
        info["warnings"].append(str(e))
        return info

    parsed = urlparse(url)
    info["domain"] = parsed.hostname or ""
    info["protocol"] = parsed.scheme.upper()
    if parsed.scheme == "http":
        info["warnings"].append("Connexion non chiffrée (http) — "
                                "préférez https si disponible.")

    try:
        r = requests.head(url, headers=UA, timeout=timeout, allow_redirects=True)
        if r.status_code >= 400 or r.status_code == 405:
            r = requests.get(url, headers=UA, timeout=timeout, stream=True,
                             allow_redirects=True)
            r.close()
        info["ok"] = r.status_code < 400
        info["redirects"] = len(r.history)
        info["final_url"] = r.url
        if r.history:
            dom0 = (urlparse(url).hostname or "").lower()
            dom1 = (urlparse(r.url).hostname or "").lower()
            if dom0 != dom1:
                info["warnings"].append(
                    f"Redirection vers un autre domaine : {dom1}")
        ct = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        info["content_type"] = ct
        for pref, kind in MIME_KINDS.items():
            if ct.startswith(pref):
                info["kind"] = kind
                break
        cd = r.headers.get("Content-Disposition", "")
        if "filename=" in cd:
            import re
            m = re.search(r'filename="?([^";]+)"?', cd)
            if m:
                info["filename"] = m.group(1)
        size = r.headers.get("Content-Length")
        if size and size.isdigit():
            info["size"] = int(size)
        if not info["ok"]:
            info["error"] = f"Serveur a répondu : HTTP {r.status_code}"
            info["warnings"].append(f"Le serveur a renvoyé HTTP {r.status_code}.")
    except requests.exceptions.SSLError:
        info["error"] = "Certificat HTTPS invalide."
        info["warnings"].append("Certificat de sécurité invalide — ne pas "
                                "télécharger de fichier sensible depuis ce lien.")
    except requests.exceptions.ConnectionError:
        info["error"] = "Serveur inaccessible (connexion impossible)."
        info["warnings"].append("Le serveur ne répond pas — vérifiez le lien "
                                "ou votre connexion.")
    except requests.exceptions.Timeout:
        info["error"] = "Le serveur met trop de temps à répondre."
    except Exception as e:
        info["error"] = f"Analyse impossible : {e}"

    return info


def human_size(n: int) -> str:
    if not n:
        return ""
    for unit in ("o", "Ko", "Mo", "Go"):
        if n < 1024:
            return f"{n:.1f} {unit}" if unit != "o" else f"{n} o"
        n /= 1024
    return f"{n:.1f} To"
