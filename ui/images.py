# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/images.py
Tout ce qui touche aux images de l'interface :
- cover()            : découpe 16:9 nette (retire les bandes noires des miniatures
                       YouTube 4:3), redimensionnement de qualité ;
- placeholder()      : vignette de remplacement dessinée (lecture / musique),
                       à la place du sablier ;
- ThumbLoader        : téléchargement des miniatures EN PARALLÈLE avec cache ;
- logo_tile()        : pastille de logo nette (logo officiel ou lettre colorée).
Aucune dépendance autre que Pillow et requests.
"""
import io
import os
import threading
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image, ImageDraw, ImageFont, ImageTk

THUMB_W, THUMB_H = 192, 108          # 16:9
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) JohnsonDownload/3.0"}

_FONT_DIRS = ["C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu"]
_FONT_BOLD = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
_FONT_REG = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]


def _font(size, bold=True):
    for d in _FONT_DIRS:
        for name in (_FONT_BOLD if bold else _FONT_REG):
            p = os.path.join(d, name)
            if os.path.exists(p):
                try:
                    return ImageFont.truetype(p, size)
                except OSError:
                    pass
    try:
        return ImageFont.load_default(size)
    except TypeError:                      # très ancien Pillow
        return ImageFont.load_default()


def cover(img, w=THUMB_W, h=THUMB_H):
    """Remplit w×h en recadrant au centre (format « cover »).
    Une miniature YouTube 480×360 (bandes noires haut/bas) devient un 16:9 net."""
    img = img.convert("RGB")
    sw, sh = img.size
    target = w / h
    ratio = sw / sh
    if ratio < target:                     # trop haute -> on retire haut/bas
        nh = max(1, int(round(sw / target)))
        top = (sh - nh) // 2
        img = img.crop((0, top, sw, top + nh))
    elif ratio > target:                   # trop large -> on retire les côtés
        nw = max(1, int(round(sh * target)))
        left = (sw - nw) // 2
        img = img.crop((left, 0, left + nw, sh))
    # réduction en 2 temps = meilleure netteté sur les grandes images
    if img.width > w * 2:
        img = img.resize((w * 2, h * 2), Image.BILINEAR)
    return img.resize((w, h), Image.LANCZOS)


def _badge(img, text):
    """Petite pastille de durée en bas à droite (comme sur YouTube)."""
    if not text:
        return img
    img = img.convert("RGBA")
    f = _font(13)
    d = ImageDraw.Draw(img)
    tw = int(d.textlength(text, font=f))
    x1, y1 = img.width - 6, img.height - 6
    x0, y0 = x1 - tw - 12, y1 - 20
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1, y1), 5, fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img, ov)
    ImageDraw.Draw(img).text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=f,
                             fill=(255, 255, 255), anchor="mm")
    return img.convert("RGB")


def placeholder(kind="video", w=THUMB_W, h=THUMB_H):
    """Vignette de remplacement dessinée (aucune police requise pour l'icône)."""
    s = 3                                   # sur-échantillonnage anti-aliasing
    img = Image.new("RGB", (w * s, h * s), (226, 238, 250))
    d = ImageDraw.Draw(img)
    cx, cy = w * s // 2, h * s // 2
    blue = (8, 119, 201)
    if kind == "audio":
        r = 11 * s
        d.ellipse((cx - 26 * s, cy + 6 * s, cx - 26 * s + 2 * r, cy + 6 * s + 2 * r - 2 * s), fill=blue)
        d.ellipse((cx + 8 * s, cy + 1 * s, cx + 8 * s + 2 * r, cy + 1 * s + 2 * r - 2 * s), fill=blue)
        d.rectangle((cx - 26 * s + 2 * r - 3 * s, cy - 28 * s, cx - 26 * s + 2 * r, cy + 17 * s), fill=blue)
        d.rectangle((cx + 8 * s + 2 * r - 3 * s, cy - 33 * s, cx + 8 * s + 2 * r, cy + 12 * s), fill=blue)
        d.polygon([(cx - 26 * s + 2 * r - 3 * s, cy - 28 * s), (cx + 8 * s + 2 * r, cy - 33 * s),
                   (cx + 8 * s + 2 * r, cy - 24 * s), (cx - 26 * s + 2 * r - 3 * s, cy - 19 * s)], fill=blue)
    else:
        r = 26 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255))
        d.polygon([(cx - 8 * s, cy - 14 * s), (cx - 8 * s, cy + 14 * s), (cx + 16 * s, cy)], fill=blue)
    return img.resize((w, h), Image.LANCZOS)


class ThumbLoader:
    """Charge les miniatures en parallèle (4 fils) et rappelle l'interface
    dans le fil Tk. Cache mémoire : une URL n'est téléchargée qu'une fois."""

    def __init__(self, tk_root, workers=4):
        self.root = tk_root
        self.pool = ThreadPoolExecutor(max_workers=workers)
        self.cache = {}                    # (url, duration) -> PIL.Image
        self.lock = threading.Lock()
        self.photos = {}                   # références PhotoImage (anti-GC)
        self._ph = {}

    def placeholder_photo(self, kind):
        """PhotoImage de remplacement, créé une seule fois (fil Tk)."""
        if kind not in self._ph:
            self._ph[kind] = ImageTk.PhotoImage(placeholder(kind))
        return self._ph[kind]

    def request(self, url, duration, callback):
        """callback(PhotoImage) est appelé dans le fil Tk si l'image est valide."""
        if not url:
            return
        key = (url, duration or "")

        def work():
            with self.lock:
                img = self.cache.get(key)
            if img is None:
                try:
                    r = requests.get(url, headers=UA, timeout=8)
                    if r.status_code != 200 or len(r.content) < 200:
                        return
                    img = _badge(cover(Image.open(io.BytesIO(r.content))), duration)
                except Exception:
                    return
                with self.lock:
                    self.cache[key] = img

            def apply():
                try:
                    photo = ImageTk.PhotoImage(img)
                    self.photos[id(photo)] = photo
                    callback(photo)
                except Exception:
                    pass
            try:
                self.root.after(0, apply)
            except (RuntimeError, Exception):
                pass                       # fenêtre fermée pendant le chargement
        self.pool.submit(work)


# ------------------------------------------------------------------- logos
_PALETTE = [(8, 119, 201), (0, 51, 102), (21, 150, 106), (183, 121, 31),
            (110, 70, 190), (192, 57, 43), (0, 130, 150), (60, 90, 170)]


def logo_tile(logo, name, size=56):
    """Pastille de logo NETTE (size×size) :
    - avec un logo officiel : fond blanc arrondi + logo ajusté (jamais déformé,
      jamais agrandi de façon floue) ;
    - sans logo : lettre initiale blanche sur fond de couleur (aucun faux logo)."""
    s = 4
    big = size * s
    tile = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    if logo is not None:
        d.rounded_rectangle((0, 0, big - 1, big - 1), radius=14 * s, fill=(255, 255, 255, 255),
                            outline=(214, 226, 240, 255), width=s)
        inner = int(big * 0.62)
        lg = logo.convert("RGBA")
        ratio = min(inner / lg.width, inner / lg.height)
        ratio = min(ratio, 2.0)            # on n'agrandit pas à l'excès
        nw, nh = max(1, int(lg.width * ratio)), max(1, int(lg.height * ratio))
        lg = lg.resize((nw, nh), Image.LANCZOS)
        tile.alpha_composite(lg, ((big - nw) // 2, (big - nh) // 2))
    else:
        color = _PALETTE[sum(ord(c) for c in name) % len(_PALETTE)]
        d.rounded_rectangle((0, 0, big - 1, big - 1), radius=14 * s, fill=color + (255,))
        letter = (name.strip()[:1] or "?").upper()
        d.text((big / 2, big / 2 + s), letter, font=_font(int(big * 0.5)),
               fill=(255, 255, 255, 255), anchor="mm")
    return tile.resize((size, size), Image.LANCZOS)
