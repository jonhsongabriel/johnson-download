# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/logos.py
Récupère le logo (favicon) de chaque logiciel depuis son SITE OFFICIEL.
- Aucun logo inventé : si le site ne répond pas, on garde l'icône texte.
- Cache disque (%LOCALAPPDATA%/JohnsonDownload/logos) pour ne télécharger
  qu'une fois.
"""
import os
import requests

CACHE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
                         "JohnsonDownload", "logos")
UA = {"User-Agent": "JohnsonDownload/3.0"}
TIMEOUT = 6


def favicon_path(site_url, size=128):
    """Chemin local du logo du site (téléchargé au besoin), ou None.
    Taille 128 pour un rendu net sur les grandes cartes."""
    try:
        domain = site_url.split("/")[2]
    except IndexError:
        return None
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"{domain.replace('.', '_')}_{size}.png")
    if os.path.exists(path) and os.path.getsize(path) > 100:
        return path
    try:
        r = requests.get("https://www.google.com/s2/favicons",
                         params={"domain": domain, "sz": size},
                         headers=UA, timeout=TIMEOUT)
        if r.status_code == 200 and len(r.content) > 100:
            with open(path, "wb") as f:
                f.write(r.content)
            return path
    except Exception:
        pass
    return None
