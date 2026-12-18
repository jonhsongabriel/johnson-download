# -*- coding: utf-8 -*-
"""
Johnson Download — core/updater.py
Vérification de mise à jour (CDC §13) via l'API GitHub Releases.
- get_latest_version() : version publiée sur GitHub
- compare_versions()   : comparaison sémantique simple
- download_update()    : téléchargement du nouvel exe (avec reprise curl)
L'utilisateur décide : jamais d'installation automatique sans confirmation.
"""
from __future__ import annotations

import re
import subprocess
import sys

import requests

API = "https://api.github.com/repos/jonhsongabriel/johnson-download/releases/latest"
UA = {"User-Agent": "JohnsonDownload-Updater"}


def get_latest_version(timeout: int = 10) -> str | None:
    """Renvoie la version du dernier tag publié, ex. 'v2.9' ; None si offline."""
    try:
        r = requests.get(API, headers=UA, timeout=timeout)
        if r.status_code == 200:
            tag = r.json().get("tag_name", "")
            return tag.lstrip("v") or None
    except Exception:
        pass
    return None


def compare_versions(a: str, b: str) -> int:
    """Renvoie 1 si a > b, -1 si a < b, 0 si égaux. Tolère v2.8 / 2.8.0."""
    def parts(s: str) -> list[int]:
        return [int(x) for x in re.findall(r"\d+", s)] or [0]
    pa, pb = parts(a), parts(b)
    while len(pa) < len(pb):
        pa.append(0)
    while len(pb) < len(pa):
        pb.append(0)
    return (pa > pb) - (pa < pb)


def release_url() -> str:
    return "https://github.com/jonhsongabriel/johnson-download/releases/latest"
