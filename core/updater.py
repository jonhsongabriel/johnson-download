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


def latest_asset_url(timeout: int = 10) -> str | None:
    """URL de l'exe principal du dernier release.
    On choisit 'Johnson.Download.exe' (nom normalisé par GitHub) : c'est l'exe
    autonome. On exclut Setup/Portable/Uninstall qui ne sont pas la bonne cible."""
    try:
        r = requests.get(API, headers=UA, timeout=timeout)
        if r.status_code != 200:
            return None
        assets = r.json().get("assets", [])
        # 1er choix : l'exe autonome (Johnson.Download.exe)
        for asset in assets:
            name = asset.get("name", "").lower()
            if name in ("johnson download.exe", "johnson.download.exe"):
                return asset.get("browser_download_url")
        # 2e choix : un exe qui n'est ni Setup, ni Portable, ni Uninstall
        for asset in assets:
            name = asset.get("name", "").lower()
            if name.endswith(".exe") and not any(x in name for x in
                    ("setup", "portable", "uninstall")):
                return asset.get("browser_download_url")
    except Exception:
        pass
    return None


def download_update(dest: str, progress=None, timeout: int = 30) -> bool:
    """Télécharge le nouvel exe dans `dest` (chemin temporaire). True si OK."""
    url = latest_asset_url(timeout)
    if not url:
        return False
    try:
        with requests.get(url, headers=UA, stream=True, timeout=timeout,
                          allow_redirects=True) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0))
            done = 0
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 256):
                    if chunk:
                        f.write(chunk)
                        done += len(chunk)
                        if progress and total:
                            progress(done / total * 100)
        return True
    except Exception:
        return False
