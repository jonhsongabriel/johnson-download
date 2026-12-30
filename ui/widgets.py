# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/widgets.py
Composants réutilisables aux couleurs de la maquette :
carte, zone défilante, pastille, stat-card, carte logiciel (logo net),
carte résultat de recherche (miniature 16:9), grille responsive, toast.
"""
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk

from ui import theme3 as T
from ui.images import logo_tile


# --------------------------------------------------------------------- base
def card(parent, bg=T.WHITE, **kw):
    return tk.Frame(parent, bg=bg, highlightbackground=T.LINE,
                    highlightthickness=1, **kw)


def pill(parent, text, bg=T.SKY, fg=T.BLUE):
    return tk.Label(parent, text=text, bg=bg, fg=fg,
                    font=(T.FONT, 8, "bold"), padx=9, pady=3)


def autowrap(label, pad=0):
    """Le retour à la ligne suit la largeur réelle du texte (plus de coupures)."""
    def _w(e):
        w = max(80, e.width - pad)
        if int(str(label.cget("wraplength")) or 0) != w:
            label.config(wraplength=w)
    label.bind("<Configure>", _w)
    return label


def button(parent, text, command, kind="primary", **kw):
    """Bouton plat avec survol. kind : primary | secondary | success | link."""
    styles = {
        "primary":   (T.BLUE, T.WHITE, "#066ab4", T.WHITE),
        "secondary": (T.SKY, T.BLUE, "#d7ebfb", T.BLUE),
        "success":   (T.GREEN, T.WHITE, "#11805a", T.WHITE),
        "link":      (T.WHITE, T.MUTED, T.WHITE, T.BLUE),
    }
    bg, fg, hover, hfg = styles[kind]
    padx = kw.pop("padx", 16 if kind != "link" else 4)
    pady = kw.pop("pady", 7 if kind != "link" else 7)
    font = kw.pop("font", (T.FONT, 9 if kind == "link" else 10,
                           "normal" if kind == "link" else "bold"))
    b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                  activebackground=hover, activeforeground=hfg, relief="flat",
                  bd=0, highlightthickness=0, cursor="hand2", font=font,
                  padx=padx, pady=pady, **kw)
    b.bind("<Enter>", lambda e: b.config(bg=hover, fg=hfg))
    b.bind("<Leave>", lambda e: b.config(bg=bg, fg=fg))
    return b


# ---------------------------------------------------------- zone défilante
_REGISTRY = {}          # frame externe -> canvas
_WHEEL_BOUND = set()


def _wheel_dispatch(e):
    """Fait défiler uniquement la zone sous le pointeur (et seulement si son
    contenu dépasse) : plus de défilement parasite des pages cachées."""
    try:
        w = e.widget.winfo_containing(e.x_root, e.y_root)
    except (tk.TclError, KeyError):
        return
    while w is not None:
        if w in _REGISTRY:
            canvas = _REGISTRY[w]
            try:
                bbox = canvas.bbox("all")
                if bbox and (bbox[3] - bbox[1]) > canvas.winfo_height():
                    step = -1 if e.delta > 0 else 1
                    canvas.yview_scroll(step * 3, "units")
            except tk.TclError:
                pass
            return
        w = getattr(w, "master", None)


def scrollable(parent, bg):
    """Zone défilante : (cadre externe, cadre interne). Le contenu n'est jamais
    coupé ; la molette agit sur la zone survolée."""
    outer = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(outer, bg=bg, highlightthickness=0, bd=0,
                       yscrollincrement=20)
    sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)
    inner.bind("<Configure>", lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")))
    win = canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win, width=e.width))
    _REGISTRY[outer] = canvas
    top = parent.winfo_toplevel()
    if top not in _WHEEL_BOUND:
        top.bind_all("<MouseWheel>", _wheel_dispatch, add="+")
        _WHEEL_BOUND.add(top)
    outer.bind("<Destroy>", lambda e: _REGISTRY.pop(outer, None))
    return outer, inner


# ------------------------------------------------------------ grille responsive
class ResponsiveGrid:
    """Place des cartes en N colonnes selon la largeur disponible.
    N = largeur // largeur_min_d_une_carte (entre 1 et max_cols)."""

    def __init__(self, container, min_col_width, gap=T.GAP, max_cols=3):
        self.c = container
        self.min_w = min_col_width
        self.gap = gap
        self.max_cols = max_cols
        self.items = []
        self._cols = 0
        self._job = None
        container.bind("<Configure>", self._on_conf, add="+")

    def set_items(self, widgets):
        self.items = list(widgets)
        self._layout(force=True)

    def _on_conf(self, _e):
        if self._job:
            try:
                self.c.after_cancel(self._job)
            except tk.TclError:
                return
        self._job = self.c.after(60, self._layout)

    def _layout(self, force=False):
        self._job = None
        try:
            w = self.c.winfo_width()
        except tk.TclError:
            return
        cols = max(1, min(self.max_cols, (w + self.gap) // (self.min_w + self.gap)))
        if cols == self._cols and not force:
            return
        self._cols = cols
        for i in range(6):
            self.c.columnconfigure(i, weight=1 if i < cols else 0,
                                   uniform="g" if i < cols else "")
        for i, it in enumerate(self.items):
            r, col = divmod(i, cols)
            it.grid(row=r, column=col, sticky="nsew",
                    padx=(0, self.gap if col < cols - 1 else 0),
                    pady=(0, self.gap))


# ---------------------------------------------------------------- stat-card
def stat(parent, icon, value, label):
    c = card(parent, height=74)
    c.pack_propagate(False)
    tk.Label(c, text=icon, bg=T.SKY, fg=T.BLUE, font=(T.FONT, 13),
             width=3).pack(side="left", padx=(12, 8), fill="y")
    box = tk.Frame(c, bg=T.WHITE)
    box.pack(side="left", fill="y", pady=10)
    tk.Label(box, text=value, bg=T.WHITE, fg=T.INK,
             font=(T.FONT, 15, "bold"), anchor="w").pack(fill="x")
    tk.Label(box, text=label, bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 8), anchor="w").pack(fill="x")
    return c


# ------------------------------------------------------------- carte logiciel
def software_card(parent, software, on_download, on_guide, on_site=None,
                  logo_path=None):
    """Carte logiciel : logo net (ou lettre colorée), nom, description qui
    s'adapte à la largeur, méta, boutons alignés en bas de carte.
    c.set_logo(image_PIL_ou_None) met à jour le logo sans reconstruire la carte."""
    c = card(parent)
    inner = tk.Frame(c, bg=T.WHITE)
    inner.pack(fill="both", expand=True, padx=T.CARD_PAD, pady=T.CARD_PAD)

    # --- boutons et méta ancrés en bas : les cartes d'une même rangée s'alignent
    actions = tk.Frame(inner, bg=T.WHITE)
    actions.pack(side="bottom", fill="x", pady=(14, 0))
    meta = tk.Frame(inner, bg=T.WHITE)
    meta.pack(side="bottom", fill="x", pady=(12, 0))

    # --- en-tête : logo + nom + sous-titre
    top = tk.Frame(inner, bg=T.WHITE)
    top.pack(fill="x")
    tile = tk.Label(top, bg=T.WHITE, bd=0)
    tile.pack(side="left")
    box = tk.Frame(top, bg=T.WHITE)
    box.pack(side="left", fill="x", expand=True, padx=(14, 0))
    tk.Label(box, text=software.name, bg=T.WHITE, fg=T.INK,
             font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
    tk.Label(box, text=software.tagline, bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 9), anchor="w").pack(fill="x", pady=(2, 0))

    desc = tk.Label(inner, text=software.description, bg=T.WHITE, fg=T.INK,
                    font=(T.FONT, 10), justify="left", anchor="nw")
    desc.pack(fill="x", pady=(14, 0))
    autowrap(desc)

    # --- méta : pastille + « Windows · Gratuit » ; source officielle à droite
    left = tk.Frame(meta, bg=T.WHITE)
    left.pack(side="left")
    pill(left, software.subcategory).pack(side="left")
    tk.Label(left, text="Windows · Gratuit", bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 9)).pack(side="left", padx=(10, 0))
    tk.Label(meta, text="✔ Source officielle", bg=T.WHITE, fg=T.GREEN,
             font=(T.FONT, 9, "bold")).pack(side="right")

    # --- boutons
    button(actions, "Télécharger", lambda: on_download(software)).pack(side="left")
    button(actions, "Guide", lambda: on_guide(software),
           kind="secondary").pack(side="left", padx=(10, 0))
    if on_site:
        button(actions, "Site officiel ↗", lambda: on_site(software),
               kind="link").pack(side="right")

    # --- logo (mise à jour possible après coup)
    def set_logo(img):
        try:
            tile_img = ImageTk.PhotoImage(logo_tile(img, software.name, 56))
            tile.config(image=tile_img)
            tile.image = tile_img            # évite le garbage collector
        except tk.TclError:
            pass
    c.set_logo = set_logo
    first = None
    if logo_path:
        try:
            first = Image.open(logo_path).convert("RGBA")
        except Exception:
            first = None
    set_logo(first)
    return c


# ------------------------------------------------- carte résultat de recherche
def media_card(parent, r, on_download, on_view, loader):
    """Miniature 16:9 à gauche (comme la 2.x), infos à droite, boutons en bas."""
    c = card(parent)
    inner = tk.Frame(c, bg=T.WHITE)
    inner.pack(fill="both", expand=True, padx=14, pady=14)
    inner.columnconfigure(1, weight=1)
    inner.rowconfigure(0, weight=1)

    audio = "audio" in (r.get("kind") or "").lower() or \
        "soundcloud" in (r.get("kind") or "").lower()
    thumb = tk.Label(inner, image=loader.placeholder_photo("audio" if audio else "video"),
                     bd=0, bg=T.WHITE)
    thumb.grid(row=0, column=0, sticky="nw")
    thumb.image = loader.placeholder_photo("audio" if audio else "video")

    def _set(photo):
        if thumb.winfo_exists():
            thumb.config(image=photo)
            thumb.image = photo
    loader.request(r.get("thumb"), r.get("duration"), _set)

    info = tk.Frame(inner, bg=T.WHITE)
    info.grid(row=0, column=1, sticky="nsew", padx=(14, 0))

    kind = r.get("kind") or ("Audio" if audio else "Vidéo")
    pill(info, kind, bg="#e8f7f0" if audio else T.SKY,
         fg=T.GREEN if audio else T.BLUE).pack(anchor="w")

    title = (r.get("title") or "").strip()
    if len(title) > 110:
        title = title[:107].rstrip() + "…"
    t = tk.Label(info, text=title, bg=T.WHITE, fg=T.INK, font=(T.FONT, 11, "bold"),
                 justify="left", anchor="nw")
    t.pack(fill="x", pady=(8, 0))
    autowrap(t)

    meta = " · ".join(x for x in (r.get("channel"), r.get("duration")) if x)
    if meta:
        m = tk.Label(info, text=meta, bg=T.WHITE, fg=T.MUTED, font=(T.FONT, 9),
                     justify="left", anchor="nw")
        m.pack(fill="x", pady=(4, 0))
        autowrap(m)

    actions = tk.Frame(info, bg=T.WHITE)
    actions.pack(side="bottom", fill="x", pady=(12, 0))
    button(actions, "⬇ Télécharger", lambda: on_download(r)).pack(side="left")
    button(actions, "Voir ↗", lambda: on_view(r), kind="secondary").pack(
        side="left", padx=(10, 0))
    return c


# -------------------------------------------------------------------- toast
def toast(parent, msg, bg=T.NAVY):
    t = tk.Label(parent, text=msg, bg=bg, fg=T.WHITE,
                 font=(T.FONT, 10), padx=18, pady=10)

    def _show():
        t.place(relx=0.5, rely=1.0, y=-40, anchor="s")
        t.after(2600, t.place_forget)
    t.after(0, _show)
    return t
