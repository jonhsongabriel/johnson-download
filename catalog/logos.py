# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/logos.py
Récupère le logo de chaque logiciel depuis son SITE OFFICIEL.
- Aucun logo inventé : sans logo trouvé, l'interface dessine une lettre colorée.
- Ordre de qualité : 1) assets/logos/<nom>.png fourni par vous (prioritaire),
  2) grande icône déclarée par le site (apple-touch-icon, icônes « sizes »),
  3) /apple-touch-icon.png, /favicon.ico,
  4) DuckDuckGo puis Google (secours).
- Cache disque (%LOCALAPPDATA%/JohnsonDownload/logos) : un logo n'est téléchargé
  qu'une fois ; un échec est mémorisé 24 h pour ne pas ralentir l'application.
"""
import io
import os
import re
import time
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image

CACHE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
                         "JohnsonDownload", "logos")
LOCAL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "assets", "logos")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) JohnsonDownload/3.0"}
TIMEOUT = 6
GOOD_ENOUGH = 64          # côté minimal (px) à partir duquel on arrête de chercher
NEG_TTL = 24 * 3600

_LINK = re.compile(r"<link\b[^>]*>", re.I)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _attr(tag, name):
    m = re.search(name + r"\s*=\s*([\"'])(.*?)\1", tag, re.I | re.S)
    return m.group(2).strip() if m else ""


def _declared_icons(html, base):
    """Icônes déclarées dans la page, triées de la plus grande à la plus petite."""
    found = []
    for tag in _LINK.findall(html):
        rel = _attr(tag, "rel").lower()
        href = _attr(tag, "href")
        if not href or "icon" not in rel or "mask-icon" in rel:
            continue
        if href.lower().split("?")[0].endswith(".svg"):
            continue                       # Pillow ne lit pas le SVG
        size = 0
        m = re.search(r"(\d+)x(\d+)", _attr(tag, "sizes"))
        if m:
            size = max(int(m.group(1)), int(m.group(2)))
        elif "apple-touch" in rel:
            size = 180
        else:
            size = 32
        if "apple-touch" in rel:
            size += 1                       # à taille égale, l'apple-touch est plus net
        found.append((size, urljoin(base, href)))
    found.sort(reverse=True)
    return [u for _, u in found]


def _fetch_image(url):
    try:
        r = requests.get(url, headers=UA, timeout=TIMEOUT)
        if r.status_code != 200 or len(r.content) < 120:
            return None
        img = Image.open(io.BytesIO(r.content))
        img.load()
        return img
    except Exception:
        return None


def _best_side(img):
    return min(img.size)


def _candidates(site_url):
    p = urlparse(site_url)
    base = f"{p.scheme or 'https'}://{p.netloc}/"
    urls = []
    try:
        r = requests.get(site_url, headers=UA, timeout=TIMEOUT)
        if r.status_code == 200:
            urls += _declared_icons(r.text[:200000], r.url)
    except Exception:
        pass
    urls += [urljoin(base, "apple-touch-icon.png"), urljoin(base, "favicon.ico"),
             f"https://icons.duckduckgo.com/ip3/{p.netloc}.ico",
             f"https://www.google.com/s2/favicons?domain={p.netloc}&sz=128"]
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def logo_image(site_url, name=""):
    """Retourne une image PIL (RGBA) du logo, ou None. Ne lève jamais d'exception."""
    try:
        # 1) logo fourni localement
        for ext in ("png", "webp", "jpg", "ico"):
            p = os.path.join(LOCAL_DIR, f"{slug(name)}.{ext}")
            if name and os.path.exists(p):
                return Image.open(p).convert("RGBA")
        domain = urlparse(site_url).netloc
        if not domain:
            return None
        os.makedirs(CACHE_DIR, exist_ok=True)
        key = re.sub(r"[^a-z0-9]+", "_", domain.lower())
        path = os.path.join(CACHE_DIR, f"{key}.png")
        neg = path + ".none"
        if os.path.exists(path) and os.path.getsize(path) > 200:
            return Image.open(path).convert("RGBA")
        if os.path.exists(neg) and time.time() - os.path.getmtime(neg) < NEG_TTL:
            return None
        best = None
        for url in _candidates(site_url):
            img = _fetch_image(url)
            if img is None:
                continue
            if best is None or _best_side(img) > _best_side(best):
                best = img
            if _best_side(best) >= GOOD_ENOUGH:
                break
        if best is None:
            open(neg, "w").close()
            return None
        best = best.convert("RGBA")
        best.save(path, "PNG")
        return best
    except Exception:
        return None


def favicon_path(site_url, size=128):
    """Compatibilité 3.0 initiale : chemin du logo en cache (ou None)."""
    img = logo_image(site_url)
    if img is None:
        return None
    key = re.sub(r"[^a-z0-9]+", "_", urlparse(site_url).netloc.lower())
    path = os.path.join(CACHE_DIR, f"{key}.png")
    return path if os.path.exists(path) else None
