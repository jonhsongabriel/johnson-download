# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/widgets.py
Petits composants réutilisables, aux couleurs de la maquette :
stat-card, carte logiciel, pill, toast, barre de recherche.
"""
import tkinter as tk
from tkinter import ttk
from ui import theme3 as T


def card(parent, bg=T.WHITE, **kw):
    f = tk.Frame(parent, bg=bg, highlightbackground=T.LINE,
                 highlightthickness=1, **kw)
    return f


def scrollable(parent, bg):
    """Zone défilante (molette + barre) : le contenu ne reste jamais coupé,
    la pagination est toujours atteignable."""
    outer = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(outer, bg=bg, highlightthickness=0, bd=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)
    inner.bind("<Configure>", lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")))
    win = canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    def _resize(e):
        canvas.itemconfigure(win, width=e.width)
    canvas.bind("<Configure>", _resize)

    def _wheel(e):
        try:
            canvas.yview_scroll(-1 * (e.delta // 120), "units")
        except tk.TclError:
            pass
    # molette sur la zone et ses enfants
    for w in (outer, canvas, inner):
        w.bind_all("<MouseWheel>", _wheel, add="+")
    return outer, inner


def pill(parent, text, bg=T.SKY, fg=T.BLUE):
    return tk.Label(parent, text=text, bg=bg, fg=fg,
                    font=(T.FONT, 8, "bold"), padx=8, pady=2)


def stat(parent, icon, value, label):
    """Carte statistique de l'accueil."""
    c = card(parent, height=74)
    c.pack_propagate(False)
    ic = tk.Label(c, text=icon, bg=T.SKY, fg=T.BLUE,
                  font=(T.FONT, 13), width=3)
    ic.pack(side="left", padx=(12, 8), fill="y")
    box = tk.Frame(c, bg=T.WHITE)
    box.pack(side="left", fill="y", pady=10)
    tk.Label(box, text=value, bg=T.WHITE, fg=T.INK,
             font=(T.FONT, 15, "bold"), anchor="w").pack(fill="x")
    tk.Label(box, text=label, bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 8), anchor="w").pack(fill="x")
    return c


def software_card(parent, software, on_download, on_guide, on_site=None,
                  logo_path=None):
    """Carte logiciel conforme à la maquette : logo réel (ou icône texte si
    indisponible), nom, tag, description, méta, boutons Télécharger / Guide."""
    c = card(parent)
    c.configure(cursor="hand2")

    top = tk.Frame(c, bg=T.WHITE)
    top.pack(fill="x", padx=14, pady=(12, 4))
    ic = tk.Label(top, bg=T.SKY, width=3)
    logo_img = None
    if logo_path:
        try:
            from PIL import Image, ImageTk
            img = Image.open(logo_path).resize((28, 28), Image.LANCZOS)
            logo_img = ImageTk.PhotoImage(img)
            ic.config(image=logo_img)
        except Exception:
            logo_img = None
    if logo_img is None:
        ic.config(text=software.icon, fg=T.NAVY, font=(T.FONT, 13))
    ic.image = logo_img          # évite le garbage collector
    ic.pack(side="left")
    box = tk.Frame(top, bg=T.WHITE)
    box.pack(side="left", padx=(10, 0), fill="x", expand=True)
    tk.Label(box, text=software.name, bg=T.WHITE, fg=T.INK,
             font=(T.FONT, 11, "bold"), anchor="w").pack(fill="x")
    tk.Label(box, text=software.tagline, bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 8), anchor="w").pack(fill="x")
    pill(top, software.subcategory).pack(side="right", pady=(2, 0))

    tk.Label(c, text=software.description, bg=T.WHITE, fg=T.INK,
             font=(T.FONT, 9), wraplength=250, justify="left",
             anchor="w").pack(fill="x", padx=14)

    meta = tk.Frame(c, bg=T.WHITE)
    meta.pack(fill="x", padx=14, pady=(6, 2))
    tk.Label(meta, text="Windows · Gratuit", bg=T.WHITE, fg=T.MUTED,
             font=(T.FONT, 8), anchor="w").pack(side="left")
    tk.Label(meta, text="✔ Source officielle", bg=T.WHITE, fg=T.GREEN,
             font=(T.FONT, 8, "bold"), anchor="e").pack(side="right")

    actions = tk.Frame(c, bg=T.WHITE)
    actions.pack(fill="x", padx=14, pady=(6, 12))
    tk.Button(actions, text="Télécharger", command=lambda: on_download(software),
              bg=T.BLUE, fg=T.WHITE, activebackground="#066ab4",
              activeforeground=T.WHITE, relief="flat", bd=0, cursor="hand2",
              font=(T.FONT, 9, "bold"), padx=12, pady=5).pack(side="left")
    tk.Button(actions, text="Guide", command=lambda: on_guide(software),
              bg=T.SKY, fg=T.BLUE, activebackground="#d5e",
              activeforeground=T.BLUE, relief="flat", bd=0, cursor="hand2",
              font=(T.FONT, 9, "bold"), padx=12, pady=5).pack(side="left",
                                                              padx=(8, 0))
    if on_site:
        tk.Button(actions, text="Site officiel ↗", command=lambda: on_site(software),
                  bg=T.WHITE, fg=T.MUTED, activebackground=T.BG, relief="flat",
                  bd=0, cursor="hand2", font=(T.FONT, 8),
                  padx=6).pack(side="right")
    return c


def toast(parent, msg, bg=T.NAVY):
    """Notification éphémère en bas de la fenêtre (comme la maquette)."""
    t = tk.Label(parent, text=msg, bg=bg, fg=T.WHITE,
                 font=(T.FONT, 10), padx=18, pady=10)

    def _show():
        t.place(relx=0.5, rely=1.0, y=-40, anchor="s")
        t.after(2600, t.place_forget)
    t.after(0, _show)
    return t
