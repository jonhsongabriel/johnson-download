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
    """Logo net du site : 1) icône déclarée par le site (apple-touch),
    2) DuckDuckGo (haute qualité), 3) Google fallback. Cache local."""
    try:
        domain = site_url.split("/")[2]
    except IndexError:
        return None
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"{domain.replace('.', '_')}_{size}.png")
    if os.path.exists(path) and os.path.getsize(path) > 500:
        return path
    sources = [
        # Logo officiel hébergé par l'éditeur lui-même (7-zip.org)
        f"https://{domain}/favicon.ico",
        f"https://icons.duckduckgo.com/ip3/{domain}.ico",
        f"https://www.google.com/s2/favicons?domain={domain}&sz={size}",
    ]
    for url in sources:
        try:
            r = requests.get(url, headers=UA, timeout=TIMEOUT)
            if r.status_code == 200 and len(r.content) > 500:
                with open(path, "wb") as f:
                    f.write(r.content)
                return path
        except Exception:
            continue
    return None
