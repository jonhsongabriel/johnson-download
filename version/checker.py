# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — version/checker.py
Vérification des versions réelles via les sources officielles (§3.E, §4).
- GitHub API pour les projets hébergés sur GitHub (Git, VS Code…)
- Endpoints officiels des éditeurs pour les autres
Règle absolue : si la source est indisponible, on renvoie None -> l'UI affiche
« À vérifier ». JAMAIS de version inventée.
"""
from __future__ import annotations

import requests

UA = {"User-Agent": "JohnsonDownload/3.0"}
TIMEOUT = 8

# name -> fonction qui renvoie la version (str) ou None
# Toutes les sources sont officielles.
def _github_latest(repo: str):
    """Dernière release d'un dépôt GitHub (tag sans 'v')."""
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/releases/latest",
                         headers=UA, timeout=TIMEOUT)
        if r.status_code == 200:
            return (r.json().get("tag_name") or "").lstrip("v") or None
    except Exception:
        pass
    return None


def _pypi_latest(pkg: str):
    """Dernière version publiée sur PyPI (source officielle Python)."""
    try:
        r = requests.get(f"https://pypi.org/pypi/{pkg}/json", headers=UA,
                         timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json().get("info", {}).get("version")
    except Exception:
        pass
    return None


def _python_latest():
    """Version courante affichée sur python.org (page officielle de téléchargement)."""
    try:
        r = requests.get("https://www.python.org/downloads/", headers=UA,
                         timeout=TIMEOUT)
        if r.status_code == 200:
            import re
            m = re.search(r"Download Python (\d+\.\d+\.\d+)", r.text)
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


def _node_latest():
    """Version LTS actuelle via l'API officielle nodejs.org."""
    try:
        r = requests.get("https://nodejs.org/dist/index.json", headers=UA,
                         timeout=TIMEOUT)
        if r.status_code == 200:
            for entry in r.json():
                if entry.get("lts"):
                    return entry.get("version", "").lstrip("v") or None
    except Exception:
        pass
    return None


def _vlc_latest():
    """Dernière version VLC via l'API officielle de VideoLAN."""
    try:
        r = requests.get("https://update.videolan.org/vlc/last/win64/",
                         headers=UA, timeout=TIMEOUT, allow_redirects=True)
        # La page de téléchargement effectif ne donne pas toujours un numéro ;
        # on interroge la version affichée sur le site officiel.
        r2 = requests.get("https://www.videolan.org/vlc/", headers=UA,
                          timeout=TIMEOUT)
        if r2.status_code == 200:
            import re
            m = re.search(r"VLC (\d+\.\d+\.\d+)", r2.text)
            if m:
                return m.group(1)
    except Exception:
        pass
    return None


CHECKERS = {
    "Git": lambda: _github_latest("git-for-windows/git"),
    "Visual Studio Code": lambda: _github_latest("microsoft/vscode"),
    "Python": _python_latest,
    "Node.js": _node_latest,
    "VLC media player": _vlc_latest,
}

_cache = {}


def latest_version(name: str):
    """Version officielle courante du logiciel, ou None si introuvable/hors ligne."""
    if name in _cache:
        return _cache[name]
    fn = CHECKERS.get(name)
    ver = fn() if fn else None
    _cache[name] = ver
    return ver


def clear_cache():
    _cache.clear()
