# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/app3.py
Assemble le shell (sidebar fixe + pages) et les 9 pages demandées :
Accueil, Téléchargements, Applications, Développement, Espace étudiant,
Mises à jour, Guides, Historique, Paramètres.
Le moteur de téléchargement et la sécurité du projet existant sont réutilisés
(jamais dupliqués).
"""
import os
import subprocess
import sys
import threading
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ui import theme3 as T
from ui.widgets import (card, pill, software_card, stat, toast, scrollable,
                        button, ResponsiveGrid, autowrap)
from ui.images import ThumbLoader
from ui.media_results import MediaResults
from catalog import official, packs as packs_mod, guides
from catalog.limits import (FREE_ONLINE_DAILY, FREE_SOFT_DAILY,
                            PRO_UPGRADE_MSG as limits_msg)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

try:
    from core.security import validate_url
    from core.inspector import inspect_url, human_size
    HAS_MODULES = True
except ImportError:
    HAS_MODULES = False

try:
    from version import checker
except ImportError:
    checker = None

DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads",
                           "Johnson Download")
APP_NAME3 = "Johnson Download 3.0"


class App3:
    """Contrôleur des pages de l'interface 3.0."""

    def __init__(self, shell):
        self.shell = shell
        self.download_dir = DEFAULT_DIR
        self.catalog_versions = {}   # name -> version trouvée (ou None)
        os.makedirs(self.download_dir, exist_ok=True)
        from concurrent.futures import ThreadPoolExecutor
        self.loader = ThumbLoader(shell)            # miniatures (4 fils)
        self.logo_pool = ThreadPoolExecutor(max_workers=4)   # logos
        self._logo_mem = {}                         # nom -> image du logo
        self._register_all()

    # ------------------------------------------------------------ enregistrement
    def _register_all(self):
        reg = self.shell.register_page
        reg("Accueil", self.page_home)
        reg("Téléchargements", self.page_downloads)
        reg("Applications", lambda f: self.page_catalog(f, "Applications"))
        reg("Développement", lambda f: self.page_catalog(f, "Développement"))
        reg("Espace étudiant", self.page_student)
        reg("Mises à jour", self.page_updates)
        reg("Guides", self.page_guides)
        reg("Historique", self.page_history)
        reg("Paramètres", self.page_settings)

    # ------------------------------------------------------------------ helpers
    def _header(self, page, title, sub, button=None):
        head = tk.Frame(page, bg=T.BG)
        head.pack(fill="x", padx=30, pady=(24, 10))
        box = tk.Frame(head, bg=T.BG)
        box.pack(side="left")
        tk.Label(box, text=title, bg=T.BG, fg="#102c4a",
                 font=(T.FONT, 20, "bold"), anchor="w").pack(fill="x")
        tk.Label(box, text=sub, bg=T.BG, fg=T.MUTED,
                 font=(T.FONT, 10), anchor="w").pack(fill="x")
        if button:
            btn = tk.Button(head, text=button[0], command=button[1],
                            bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0,
                            cursor="hand2", font=(T.FONT, 10, "bold"),
                            padx=16, pady=9)
            btn.pack(side="right")
        return head

    def _notify(self, parent, msg):
        toast(parent, msg)

    # ------------------------------------------------------------------- pages
    def page_home(self, page):
        self._header(
            page, "Bonjour 👋, que souhaitez-vous télécharger ?",
            "Recherchez une vidéo ou collez un lien — comme dans la version 2.x.",
            ("＋ Coller un lien", self._paste_and_focus))

        # --- Recherche complète façon v2.x : source, requête, pagination
        srow = card(page)
        srow.pack(fill="x", padx=30)
        inner = tk.Frame(srow, bg=T.WHITE)
        inner.pack(fill="x", padx=14, pady=12)

        # Ligne 1 : sources + champ recherche
        lrow = tk.Frame(inner, bg=T.WHITE)
        lrow.pack(fill="x")
        tk.Label(lrow, text="⌕", bg=T.WHITE, fg=T.BLUE,
                 font=(T.FONT, 16)).pack(side="left", padx=(0, 8))
        self.search_var = tk.StringVar()
        se = tk.Entry(lrow, textvariable=self.search_var, bg=T.WHITE, fg=T.INK,
                      relief="flat", font=(T.FONT, 12), insertbackground=T.INK)
        se.pack(side="left", fill="x", expand=True, ipady=8)
        self._search_entry = se
        se.bind("<Return>", lambda e: self._media_search(0))
        self.source_var = tk.StringVar(value="Tout (toutes plateformes)")
        src = tk.OptionMenu(lrow, self.source_var, "Tout (toutes plateformes)",
                            "YouTube", "SoundCloud (musique)")
        src.config(bg=T.SKY, fg=T.NAVY, font=(T.FONT, 9), relief="flat",
                   cursor="hand2", highlightthickness=0)
        src.pack(side="left", padx=(10, 0))
        tk.Button(lrow, text="Rechercher", command=lambda: self._media_search(0),
                  bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=16, pady=7).pack(
            side="left", padx=(10, 0))

        # Ligne 2 : coller un lien (comme v2.x : un lien -> téléchargement direct)
        lrow2 = tk.Frame(inner, bg=T.WHITE)
        lrow2.pack(fill="x", pady=(8, 0))
        tk.Label(lrow2, text="⇩", bg=T.WHITE, fg=T.MUTED,
                 font=(T.FONT, 12)).pack(side="left", padx=(0, 8))
        self.link_var = tk.StringVar()
        le = tk.Entry(lrow2, textvariable=self.link_var, bg=T.SKY, fg=T.INK,
                      relief="flat", font=(T.FONT, 10), insertbackground=T.INK)
        le.pack(side="left", fill="x", expand=True, ipady=7)
        le.insert(0, "Ou collez un lien ici (vidéo, musique, fichier direct…)")
        self._link_entry = le
        le.bind("<FocusIn>", self._clear_link_placeholder)
        le.bind("<Return>", lambda e: self._download_from_link())
        self.link_fmt = tk.StringVar(value="Vidéo (meilleure qualité)")
        fmts = ["Vidéo (meilleure qualité)", "Vidéo 1080p", "Vidéo 720p",
                "MP3 (audio seulement)", "Automatique"]
        fk = tk.OptionMenu(lrow2, self.link_fmt, *fmts)
        fk.config(bg=T.SKY, fg=T.NAVY, font=(T.FONT, 9), relief="flat",
                  cursor="hand2", highlightthickness=0)
        fk.pack(side="left", padx=(10, 0))
        tk.Button(lrow2, text="Télécharger", command=self._download_from_link,
                  bg=T.GREEN, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=14, pady=7).pack(
            side="left", padx=(10, 0))

        # Corps défilant : résultats, pagination puis logiciels populaires
        body_outer, body = scrollable(page, T.BG)
        body_outer.pack(fill="both", expand=True, padx=(T.PAD, T.PAD - 10),
                        pady=(12, 0))
        self.results_info = tk.Label(body, text="", bg=T.BG, fg=T.MUTED,
                                     font=(T.FONT, 9), anchor="w")
        self.results_info.pack(fill="x", pady=(0, 8))
        self.mr_home = MediaResults(self.shell, body, self._dl_result,
                                    self._view_result, self.loader)
        self.mr_home.widget.pack(fill="x")
        self.pages_frame = tk.Frame(body, bg=T.BG)
        self.pages_frame.pack(fill="x", pady=(4, 0))
        self._media_results = []
        self._media_query = ""

        tk.Label(body, text="Logiciels populaires", bg=T.BG, fg="#102c4a",
                 font=(T.FONT, 14, "bold"), anchor="w").pack(
            fill="x", pady=(22, 12))
        grid = tk.Frame(body, bg=T.BG)
        grid.pack(fill="x", pady=(0, T.PAD))
        self._fill_software_grid(grid, official.ALL[:4])

    def _paste_and_focus(self):
        try:
            clip = self.shell.clipboard_get().strip()
            if clip.startswith("http"):
                self.link_var.set(clip)
                self._download_from_link()
                return
        except tk.TclError:
            pass
        self._link_entry.focus_set()

    def _clear_link_placeholder(self, event):
        if self.link_var.get().startswith("Ou collez un lien"):
            self.link_var.set("")

    def _download_from_link(self):
        """Télécharge le lien collé via le moteur 2.x (formats complets)."""
        url = self.link_var.get().strip()
        if not url.startswith("http"):
            self.results_info.config(
                text="⚠ Collez un lien valide, ou tapez une recherche ci-dessus.",
                fg=T.RED)
            return
        if HAS_MODULES:
            try:
                url = validate_url(url)
            except Exception as e:
                self.results_info.config(text=f"⚠ Lien refusé : {e}", fg=T.RED)
                return
        self.results_info.config(text="Téléchargement lancé…", fg=T.BLUE)
        self.shell.show_page("Téléchargements")
        # préremplit la page Téléchargements et lance
        self.link_var2 = self.link_var.get()
        self.dl_url.delete(0, "end")
        self.dl_url.insert(0, self.link_var2)
        fmt_map = {"Vidéo (meilleure qualité)": "Vidéo (meilleure qualité)",
                   "Vidéo 1080p": "Vidéo 1080p", "Vidéo 720p": "Vidéo 720p",
                   "MP3 (audio seulement)": "MP3 (audio seulement)",
                   "Automatique": "Automatique"}
        self.dl_fmt.set(fmt_map.get(self.link_fmt.get(),
                                    "Vidéo (meilleure qualité)"))
        self._download_from_entry()

    # --------------------------------------------------- recherche médias
    def _media_search(self, page_num):
        q = self.search_var.get().strip()
        if not q:
            return
        if q.startswith("http"):
            self.link_var.set(q)
            self._download_from_link()
            return
        self._media_query = q
        self.results_info.config(text=f"Recherche de « {q} »…", fg=T.MUTED)
        self.mr_home.clear()
        threading.Thread(target=self._media_worker,
                         args=(q, self.source_var.get(), page_num),
                         daemon=True).start()

    def _media_worker(self, q, source, page_num):
        from johnson_download import search_media
        results, err = search_media(q, source, page_num)

        def _show():
            try:
                if not self.mr_home.widget.winfo_exists():
                    return
            except (tk.TclError, RuntimeError):
                return
            if err:
                self.results_info.config(
                    text=f"⚠ La recherche a échoué ({err[:60]}). Vérifiez votre "
                         "connexion.", fg=T.RED)
                return
            self._media_results = results
            self._render_media_page(page_num)
            self.results_info.config(
                text=f"{len(results)} résultats pour « {q} » — page "
                     f"{page_num + 1}", fg=T.GREEN)
        try:
            self.shell.after(0, _show)
        except RuntimeError:
            pass

    def _render_media_page(self, page_num):
        for w in self.pages_frame.winfo_children():
            w.destroy()
        results = self._media_results
        if not results:
            self.mr_home.clear()
            self.results_info.config(text="Aucun résultat.", fg=T.MUTED)
            return
        self.mr_home.show(results)
        self._pager(self.pages_frame, page_num, self._media_search)

    def _pager(self, frame, page_num, go):
        """Pagination Précédent / Page x / 5 / Suivant (comme la 2.x)."""
        if page_num > 0:
            button(frame, "← Précédent", lambda: go(page_num - 1),
                   kind="secondary").pack(side="left")
        tk.Label(frame, text=f"Page {page_num + 1} / 5", bg=T.BG, fg=T.MUTED,
                 font=(T.FONT, 10)).pack(side="left", padx=14)
        if page_num < 4:
            button(frame, "Suivant →", lambda: go(page_num + 1),
                   kind="secondary").pack(side="left")

    def _view_result(self, r):
        """Ouvre la page du résultat dans le navigateur (http/https seulement)."""
        url = r.get("url") or ""
        if url.startswith(("http://", "https://")):
            import webbrowser
            webbrowser.open(url)

    def _fill_software_grid(self, grid, items):
        """Cartes logiciels en grille responsive ; logos chargés en arrière-plan
        (cache mémoire d'abord, puis disque/réseau) sans jamais bloquer.
        Les cartes vont dans un Frame DÉDIÉ : grid() et pack() ne cohabitent pas."""
        host = getattr(grid, "_cards_host", None)
        if host is not None:
            try:
                host.destroy()
            except tk.TclError:
                pass
        host = tk.Frame(grid, bg=T.BG)
        host.pack(fill="both", expand=True)
        grid._cards_host = host
        cards = [software_card(host, s, self._download_software, self._open_guide,
                               self._open_site) for s in items]
        rg = ResponsiveGrid(host, 400, max_cols=3)
        host._rg = rg
        host._rg.set_items(cards)
        # forcer le calcul de colonnes dès que la largeur est connue
        host.after(120, lambda: rg._on_conf(None))
        for c, s in zip(cards, items):
            if s.name in self._logo_mem:
                c.set_logo(self._logo_mem[s.name])
            else:
                self.logo_pool.submit(self._logo_job, c, s)

    def logo_label(self, parent, software, size=36):
        """Pastille de logo (même rendu que sur les cartes) pour les listes."""
        from PIL import ImageTk
        from ui.images import logo_tile
        lbl = tk.Label(parent, bg=T.WHITE, bd=0)

        def _set(img):
            try:
                ph = ImageTk.PhotoImage(logo_tile(img, software.name, size))
                lbl.config(image=ph)
                lbl.image = ph
            except tk.TclError:
                pass
        _set(self._logo_mem.get(software.name))
        if software.name not in self._logo_mem:
            def _job():
                from catalog import logos
                img = logos.logo_image(software.site, software.name)
                if img is None:
                    return
                self._logo_mem[software.name] = img
                try:
                    self.shell.after(0, lambda: lbl.winfo_exists() and _set(img))
                except RuntimeError:
                    pass
            self.logo_pool.submit(_job)
        return lbl

    def _logo_job(self, c, s):
        from catalog import logos
        img = logos.logo_image(s.site, s.name)
        if img is None:
            return
        self._logo_mem[s.name] = img

        def _apply():
            try:
                if c.winfo_exists():
                    c.set_logo(img)
            except tk.TclError:
                pass
        try:
            self.shell.after(0, _apply)
        except RuntimeError:
            pass

    def _dl_result(self, r):
        """Télécharge un résultat de recherche : bascule sur la page et lance."""
        self.shell.show_page("Téléchargements")
        self.dl_url.delete(0, "end")
        self.dl_url.insert(0, r["url"])
        self._download_from_entry()

    # ------------------------------------------------------- Téléchargements
    def page_downloads(self, page):
        """Corps identique à la v2.x : sous-onglets (Télécharger / Rechercher /
        Historique / Automation), étapes numérotées, sites populaires."""
        self._header(page, "Téléchargements",
                     "Vidéos, musique, fichiers — mêmes fonctions que la "
                     "version 2.x.")

        # --- Barre de sous-onglets (comme la capture v2.x)
        tabs = tk.Frame(page, bg=T.BG)
        tabs.pack(fill="x", padx=30)
        self.sub_pages = {}
        self.sub_buttons = {}
        for i, (label, icon) in enumerate([
                ("Télécharger un lien", "⬇"), ("Rechercher", "🔍"),
                ("Historique", "🕘"), ("Automation", "⚙")]):
            b = tk.Button(tabs, text=f" {icon}  {label}",
                          bg=T.WHITE if i else T.NAVY,
                          fg=T.NAVY if i else T.WHITE,
                          activebackground=T.NAVY_HOVER,
                          activeforeground=T.WHITE, relief="flat", bd=0,
                          cursor="hand2", font=(T.FONT, 10, "bold"),
                          padx=16, pady=11,
                          command=lambda n=label: self._show_sub(n))
            b.pack(side="left", padx=(0, 3))
            self.sub_buttons[label] = b

        # --- Conteneur des 4 sous-pages
        self.sub_container = tk.Frame(page, bg=T.BG)
        self.sub_container.pack(fill="both", expand=True, padx=30, pady=(8, 20))
        self._sub_frames = {}
        for label, builder in [
                ("Télécharger un lien", self._sub_dl),
                ("Rechercher", self._sub_search),
                ("Historique", self._sub_history),
                ("Automation", self._sub_automation)]:
            f = tk.Frame(self.sub_container, bg=T.BG)
            f.place(x=0, y=0, relwidth=1, relheight=1)
            builder(f)
            self._sub_frames[label] = f
        self._show_sub("Télécharger un lien")

    def _show_sub(self, name):
        for n, b in self.sub_buttons.items():
            b.config(bg=T.NAVY if n == name else T.WHITE,
                     fg=T.WHITE if n == name else T.NAVY)
        for n, f in self._sub_frames.items():
            f.tkraise() if n == name else None
        # tkraise ne suffit pas avec place : on empile dans l'ordre
        self._sub_frames[name].tkraise()

    # ------------------------------------------------- sous-onglet : coller
    def _sub_dl(self, parent):
        card_f = tk.Frame(parent, bg=T.WHITE, highlightbackground=T.LINE,
                          highlightthickness=1)
        card_f.pack(fill="x")
        inner = tk.Frame(card_f, bg=T.WHITE)
        inner.pack(fill="x", padx=18, pady=16)

        tk.Label(inner, text="1.  Collez le lien", bg=T.WHITE, fg=T.INK,
                 font=(T.FONT, 11, "bold"), anchor="w").pack(fill="x")
        row = tk.Frame(inner, bg=T.WHITE)
        row.pack(fill="x", pady=(6, 14))
        self.dl_url = tk.Entry(row, bg=T.SKY, fg=T.INK, relief="flat",
                               font=(T.FONT, 11), insertbackground=T.INK)
        self.dl_url.pack(side="left", fill="x", expand=True, ipady=9)
        self.dl_url.insert(0, "")
        self.dl_url.bind("<Return>", lambda e: self._download_from_entry())
        tk.Button(row, text="📋 Coller", command=self._paste_clipboard3,
                  bg=T.SKY, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=8).pack(
            side="left", padx=(8, 0))
        tk.Button(row, text="🔍 Inspecter", command=self._inspect_link3,
                  bg=T.SKY, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=8).pack(
            side="left", padx=(6, 0))

        tk.Label(inner, text="2.  Choisissez le format", bg=T.WHITE, fg=T.INK,
                 font=(T.FONT, 11, "bold"), anchor="w").pack(fill="x")
        self.dl_fmt = tk.StringVar(value="Automatique")
        fmts = ["Vidéo (meilleure qualité)", "Vidéo 1080p", "Vidéo 720p",
                "MP3 (audio seulement)", "Automatique"]
        cb = ttk.Combobox(inner, textvariable=self.dl_fmt, values=fmts,
                          state="readonly", font=(T.FONT, 11))
        cb.pack(fill="x", pady=(6, 14))
        self.dl_fmt.set("Automatique")

        tk.Button(inner, text="⬇   TÉLÉCHARGER MAINTENANT",
                  command=self._download_from_entry, bg=T.BLUE, fg=T.WHITE,
                  relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 13, "bold"), pady=13).pack(fill="x")

        # Sites populaires (comme la capture)
        tk.Label(parent, text="Sites populaires — copiez le lien, ou cherchez "
                              "dans l'onglet Rechercher :",
                 bg=T.BG, fg=T.MUTED, font=(T.FONT, 9), anchor="w").pack(
            fill="x", pady=(16, 4))
        sites = tk.Frame(parent, bg=T.BG)
        sites.pack(fill="x")
        for name, url in [("▶ YouTube", "https://www.youtube.com"),
                          ("♪ TikTok", "https://www.tiktok.com"),
                          ("📘 Facebook", "https://www.facebook.com"),
                          ("📷 Instagram", "https://www.instagram.com"),
                          ("𝕏 X", "https://x.com")]:
            tk.Button(sites, text=name,
                      command=lambda u=url: (self.dl_url.delete(0, "end"),
                                             self.dl_url.insert(0, u)),
                      bg=T.WHITE, fg=T.INK, relief="flat", bd=0, cursor="hand2",
                      font=(T.FONT, 9), padx=10, pady=6).pack(side="left",
                                                              padx=(0, 6))
        tk.Label(parent, text="Fonctionne avec YouTube, TikTok, Facebook, "
                              "Instagram, X…\net avec les liens directs "
                              "(image, PDF, ZIP, APK…).",
                 bg=T.BG, fg=T.MUTED, font=(T.FONT, 9), justify="left",
                 anchor="w").pack(fill="x", pady=(10, 8))

        # Barre : dossier + progression + statut (bas de la capture)
        drow = tk.Frame(parent, bg=T.BG)
        drow.pack(fill="x", pady=(6, 2))
        self.dir_label = tk.Label(drow, text=f"📁 {self.download_dir}",
                                  bg=T.BG, fg=T.MUTED, font=(T.FONT, 9),
                                  anchor="w")
        self.dir_label.pack(side="left", fill="x", expand=True)
        tk.Button(drow, text="📂 Changer", command=self._choose_dir,
                  bg=T.WHITE, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9), padx=10, pady=4).pack(side="right",
                                                          padx=(6, 0))
        tk.Button(drow, text="Ouvrir", command=self._open_dir3,
                  bg=T.WHITE, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9), padx=10, pady=4).pack(side="right")

        self.dl_progress = tk.DoubleVar(value=0)
        self.dl_bar = ttk.Progressbar(parent, mode="determinate", maximum=100,
                                      variable=self.dl_progress)
        self.dl_bar.pack(fill="x", pady=(6, 4))

        srow = tk.Frame(parent, bg=T.BG)
        srow.pack(fill="x")
        self.dl_status = tk.Label(srow, text="Prêt.", bg=T.BG, fg=T.MUTED,
                                  font=(T.FONT, 9), anchor="w", wraplength=700,
                                  justify="left")
        self.dl_status.pack(side="left", fill="x", expand=True)
        self.cancel_btn = tk.Button(srow, text="✋ Annuler",
                                    command=self._cancel_download,
                                    bg=T.WHITE, fg=T.MUTED, relief="flat",
                                    bd=0, cursor="hand2", font=(T.FONT, 9),
                                    padx=10, pady=4, state="disabled")
        self.cancel_btn.pack(side="right")

        # File d'attente (journal)
        self.queue_list = tk.Listbox(parent, bg=T.WHITE, fg=T.INK,
                                     relief="flat", font=(T.FONT, 9), height=4,
                                     highlightthickness=1,
                                     highlightbackground=T.LINE)
        self.queue_list.pack(fill="both", expand=True, pady=(8, 0))
        self.dl_queue = []

        self.cancel_flag = False
        self._dl_running = False

    # --- Automation Studio (réutilise automation/rules v2.x)
    def _refresh_automation3(self):
        if not hasattr(self, "auto_tree"):
            return
        self.auto_tree.delete(*self.auto_tree.get_children())
        try:
            from automation import rules as auto_rules
            rules_list = auto_rules.load_rules()
        except Exception:
            return
        DESC = {"move_to_category": "Classe dans Vidéos/Musique/Images…",
                "compute_sha256": "Calcule l'empreinte SHA-256",
                "notify": "Notification Windows",
                "write_log": "Écrit dans le journal"}
        for i, r in enumerate(rules_list):
            acts = ", ".join(DESC.get(a["type"], a["type"])
                             for a in r.get("actions", []))
            conds = ""
            for c in r.get("conditions", []):
                if c.get("type") == "file_type_is":
                    conds = f" si {c.get('value')}"
            self.auto_tree.insert("", "end", iid=str(i),
                                  values=(r["name"], acts + conds,
                                          "▶️ Active" if r.get("enabled")
                                          else "⏸ Désactivée"))

    def _toggle_rule3(self):
        sel = self.auto_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME3, "Sélectionnez d'abord une règle.")
            return
        try:
            from automation import rules as auto_rules
            rules_list = auto_rules.load_rules()
            r = rules_list[int(sel[0])]
            r["enabled"] = not r.get("enabled", True)
            auto_rules.save_rules(rules_list)
            self._refresh_automation3()
        except Exception as e:
            messagebox.showerror(APP_NAME3, f"Impossible de basculer : {e}")

    def _reset_rules3(self):
        try:
            from automation import rules as auto_rules
            auto_rules.save_rules(auto_rules.DEFAULT_RULES)
            self._refresh_automation3()
        except Exception as e:
            messagebox.showerror(APP_NAME3, f"Réinitialisation impossible : {e}")
    def _history_items(self):
        rows = self._load_history()
        q = (self.hist_search_var.get() or "").lower() if hasattr(self, "hist_search_var") else ""
        out = []
        for row in rows:
            title, url, fmt = row[0], row[1], row[2]
            if q and q not in (title or "").lower() and q not in (url or "").lower():
                continue
            out.append(row)
        return out

    def _show_passport3(self):
        sel = self.hist_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME3, "Sélectionnez d'abord un élément.")
            return
        rows = self._history_items()
        try:
            row = rows[int(sel[0])]
        except (IndexError, ValueError):
            return
        title = row[0]
        try:
            from storage import db as store
            p = store.get_passport(title)
        except Exception:
            p = None
        if not p:
            messagebox.showinfo(APP_NAME3, "Aucune fiche détaillée pour cet élément.")
            return
        from core.inspector import human_size
        lines = [f"📄 Fichier : {p['title']}",
                 f"🔗 URL : {p['url'] or '—'}",
                 f"📅 Date : {p['created_at']}",
                 f"📦 Taille : {human_size(p['size'] or 0)}",
                 f"🔐 SHA-256 : {p['sha256'] or '—'}",
                 f"💾 Dossier : {p['path'] or '—'}",
                 "", "🕘 Chronologie :"]
        for e in p["events"]:
            lines.append(f"  • {e['at']} — {e['kind']} {e['detail']}")
        messagebox.showinfo("🛂 Download Passport", "\n".join(lines))

    def _redownload3(self):
        sel = self.hist_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME3, "Sélectionnez d'abord un élément.")
            return
        rows = self._history_items()
        try:
            row = rows[int(sel[0])]
        except (IndexError, ValueError):
            return
        url, fmt = row[1], row[2] or "Automatique"
        self.dl_url.delete(0, "end")
        self.dl_url.insert(0, url)
        self._start_download(url, fmt)

    def _export_history3(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile="historique.csv")
        if not path:
            return
        try:
            import csv
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(["Fichier", "Format", "Lien source"])
                for row in self._history_items():
                    w.writerow(row[:3])
            messagebox.showinfo(APP_NAME3, f"Historique exporté :\n{path}")
        except OSError as e:
            messagebox.showerror(APP_NAME3, f"Export impossible : {e}")

    def _clear_history3(self):
        if not messagebox.askyesno(APP_NAME3,
                                   "Vider tout l'historique des téléchargements ?"):
            return
        try:
            from storage import db as store
            if hasattr(store, "clear_history"):
                store.clear_history()
        except Exception:
            pass
        self._refresh_history()

    def _clear_url_placeholder(self, event):
        if self.dl_url.get().startswith("Collez un lien"):
            self.dl_url.delete(0, "end")

    def _fmt_code(self):
        """Convertit le libellé du bouton radio en format du moteur 2.x."""
        try:
            from johnson_download import (FMT_BEST, FMT_1080, FMT_720,
                                          FMT_MP3, FMT_AUTO)
        except Exception:
            return "best"
        return {"Vidéo (meilleure qualité)": FMT_BEST,
                "Vidéo 1080p": FMT_1080,
                "Vidéo 720p": FMT_720,
                "MP3 (audio seulement)": FMT_MP3,
                "Automatique": FMT_AUTO}.get(self.dl_fmt.get(), FMT_BEST)

    def _validate_current_url(self):
        url = self.dl_url.get().strip()
        if not url.startswith("http"):
            self.dl_status.config(text="⚠ Collez un lien valide (http/https).",
                                  fg=T.RED)
            return None
        if HAS_MODULES:
            try:
                url = validate_url(url)
            except Exception as e:
                self.dl_status.config(text=f"⚠ Lien refusé : {e}", fg=T.RED)
                return None
        return url

    def _queue_from_entry(self):
        url = self._validate_current_url()
        if not url:
            return
        self.dl_queue.append((url, self._fmt_code()))
        self.queue_list.insert("end", f"{len(self.dl_queue)}. {url[:80]}")
        self.dl_status.config(text=f"Ajouté à la file ({len(self.dl_queue)} en "
                                   "attente). Le démarrage est automatique.",
                              fg=T.GREEN)
        self._pump_queue()

    def _pump_queue(self):
        if self._dl_running or not self.dl_queue:
            return
        url, fmt = self.dl_queue.pop(0)
        self.queue_list.delete(0)
        self._start_download(url, fmt)

    def _download_from_entry(self):
        url = self._validate_current_url()
        if not url:
            return
        if self._dl_running:
            self._queue_from_entry()
            return
        self._start_download(url, self._fmt_code())

    def _start_download(self, url, fmt):
        self.cancel_flag = False
        self._dl_running = True
        self.cancel_btn.config(state="normal")
        self.dl_progress.set(0)
        self.dl_status.config(text="Démarrage du téléchargement…", fg=T.BLUE)
        threading.Thread(target=self._dl_worker, args=(url, fmt),
                         daemon=True).start()

    def _cancel_download(self):
        self.cancel_flag = True
        self.dl_status.config(text="Annulation…", fg=T.AMBER)

    def _dl_worker(self, url, fmt):
        try:
            from johnson_download import build_ytdlp_opts, find_ffmpeg
            import yt_dlp
            ffmpeg = find_ffmpeg()

            def hook(d):
                if self.cancel_flag:
                    raise yt_dlp.utils.DownloadCancelled()
                if d["status"] == "downloading":
                    total = d.get("total_bytes") or d.get(
                        "total_bytes_estimate") or 0
                    done = d.get("downloaded_bytes", 0)
                    speed = (d.get("_speed_str") or "").strip()
                    if total:
                        pct = done / total * 100
                        self.shell.after(0, lambda: (
                            self.dl_progress.set(pct),
                            self.dl_status.config(
                                text=f"Téléchargement… {done/1e6:.1f} / "
                                     f"{total/1e6:.1f} Mo  {speed}",
                                fg=T.BLUE)))

            opts = build_ytdlp_opts(fmt, self.download_dir, ffmpeg, hook,
                                    pro=True, url=url)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
            title = (info or {}).get("title", "fichier")
            final = (info or {}).get("requested_downloads") or []
            path = final[0].get("filepath", "") if final else ""

            def _ok():
                self._record_history(title, url, fmt)
                self.dl_progress.set(100)
                self.dl_status.config(text=f"✅ Téléchargé : {title}",
                                      fg=T.GREEN)
                self._dl_running = False
                self.cancel_btn.config(state="disabled")
                self._pump_queue()
            self.shell.after(0, _ok)
        except yt_dlp.utils.DownloadCancelled:
            self.shell.after(0, lambda: self._dl_failed("Téléchargement annulé."))
        except Exception as e:
            self.shell.after(0, lambda msg=str(e): self._dl_failed(msg))

    def _dl_failed(self, msg):
        self.dl_status.config(text=f"⚠ {msg}", fg=T.RED)
        self._dl_running = False
        self.cancel_btn.config(state="disabled")
        self.dl_progress.set(0)
        self._pump_queue()

    def _record_history(self, title, url, fmt):
        try:
            from storage import db as store
            if hasattr(store, "add_history"):
                store.add_history(title, url, fmt)
        except Exception:
            pass
        self._refresh_history()

    def _refresh_history(self):
        if not hasattr(self, "hist_tree"):
            return
        self.hist_tree.delete(*self.hist_tree.get_children())
        for row in self._history_items()[:100]:
            self.hist_tree.insert("", "end", values=(row[0][:60], row[2] or "—",
                                                     row[1][:60]))

    def _ask_new_download(self):
        self.shell.show_page("Téléchargements")
        if hasattr(self, "dl_url"):
            self.dl_url.focus_set()

    # ------------------------------------------------- Catalogue / Hubs
    def page_catalog(self, page, category):
        items = official.by_category(category)
        self._header(page, category,
                     "Logiciels avec liens et versions officiels vérifiés.")

        row = tk.Frame(page, bg=T.BG)
        row.pack(fill="x", padx=T.PAD, pady=(0, 14))
        var = tk.StringVar()
        self._catalog_search_vars = getattr(self, "_catalog_search_vars", {})
        self._catalog_search_vars[page] = var
        se = tk.Entry(row, textvariable=var, bg=T.WHITE, fg=T.INK,
                      relief="flat", font=(T.FONT, 11), insertbackground=T.INK,
                      highlightthickness=1, highlightbackground=T.LINE,
                      highlightcolor=T.BLUE)
        se.pack(fill="x", ipady=9)
        se.insert(0, "")
        self._add_placeholder(se, "Rechercher un logiciel (ex : python, vidéo, "
                                  "archive…)")
        var.trace_add("write", lambda *a: self._refresh_catalog(page))

        body_outer, body = scrollable(page, T.BG)
        body_outer.pack(fill="both", expand=True, padx=(T.PAD, T.PAD - 10))
        grid = tk.Frame(body, bg=T.BG)
        grid.pack(fill="x", pady=(0, T.PAD))
        self._catalog_grid = getattr(self, "_catalog_grid", {})
        self._catalog_grid[page] = grid
        self._refresh_catalog(page)

    def _add_placeholder(self, entry, text):
        """Placeholder grisé qui disparaît au clic (champs de recherche)."""
        self._placeholder_text = text   # ignoré par les recherches
        def on_focus_in(e):
            if entry.get() == text:
                entry.delete(0, "end")
                entry.config(fg=T.INK)
        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, text)
                entry.config(fg=T.MUTED)
        entry.insert(0, text)
        entry.config(fg=T.MUTED)
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    def _refresh_catalog(self, page):
        var = self._catalog_search_vars.get(page)
        grid = self._catalog_grid.get(page)
        if not var or not grid:
            return
        # la grille peut avoir été détruite si la page a été recréée
        try:
            alive = grid.winfo_exists()
        except (tk.TclError, RuntimeError):
            alive = False
        if not alive:
            return
        q = var.get()
        if q == getattr(self, "_placeholder_text", None):
            q = ""   # le placeholder n'est pas une recherche
        # reset complet : grille + bandeau d'info (toujours en premier)
        # on marque la génération pour que les réponses réseau périmées
        # (recherche remplacée) n'écrasent pas l'affichage courant
        self._gen = getattr(self, "_gen", 0) + 1
        gen = self._gen
        grid._gen = gen
        holder = getattr(grid, "_hint_holder", None)
        if holder is not None:
            try:
                holder.destroy()
            except tk.TclError:
                pass
            grid._hint_holder = None
        for w in list(grid.winfo_children()):
            try:
                w.destroy()
            except tk.TclError:
                pass
        try:
            found = official.search(q)
        except Exception:
            found = []
        if found:
            self._online_hint(grid, q, 0)
            self._fill_software_grid(grid, found)
            return
        # PAS trouvé dans le catalogue local -> recherche EN LIGNE illimitée
        self._online_hint(grid, q, 1)
        # anti-doublon : un seul worker à la fois pour cette grille
        if getattr(grid, "_online_busy", False):
            return
        grid._online_busy = True
        gen = self._gen          # génération au moment du lancement

        def _clear_busy():
            grid._online_busy = False
        threading.Thread(target=self._online_worker,
                         args=(grid, q, _clear_busy, gen),
                         daemon=True).start()

    def _online_hint(self, grid, q, state):
        """Ligne d'information au-dessus des résultats : local, en ligne…
        (Dans un frame séparé, car la grille utilise grid(), pas pack().)"""
        holder = getattr(grid, "_hint_holder", None)
        if holder is None:
            holder = tk.Frame(grid, bg=T.BG)
            holder.pack(fill="x", pady=(0, 6))
            grid._hint_holder = holder
        for w in holder.winfo_children():
            w.destroy()
        lbl = tk.Label(holder, text="", bg=T.BG, fg=T.MUTED,
                       font=(T.FONT, 9), anchor="w")
        if not q:
            lbl.config(text=f"{len(official.ALL)} logiciels dans le catalogue "
                            "— tapez pour rechercher, y compris EN LIGNE.")
        elif state == 0:
            lbl.config(text=f"Catalogue : résultats pour « {q} ».")
        else:
            lbl.config(text=f"Recherche EN LIGNE pour « {q} » "
                            "(référentiel officiel Chocolatey)…")
        lbl.pack(fill="x")

    def _show_limit_banner(self, grid, q, what):
        """Bandeau quand la limite gratuite est atteinte — propose Pro."""
        holder = getattr(grid, "_hint_holder", None)
        if holder is not None and holder.winfo_exists():
            for w in holder.winfo_children():
                w.destroy()
            tk.Label(holder,
                     text=f"⭐ Limite gratuite atteinte ({what}).\n{limits_msg()}",
                     bg="#fdf3e0", fg=T.AMBER, font=(T.FONT, 10, "bold"),
                     wraplength=700, justify="left", anchor="w"
                     ).pack(fill="x", pady=4)
            btns = tk.Frame(holder, bg="#fdf3e0")
            btns.pack(fill="x", pady=(2, 8))
            tk.Button(btns, text="⭐ Passer Pro", command=self.shell._open_pro,
                      bg=T.GREEN, fg=T.WHITE, relief="flat", bd=0,
                      cursor="hand2", font=(T.FONT, 10, "bold"),
                      padx=14, pady=7).pack(side="left")
            tk.Button(btns, text="🛒 Acheter Pro", command=self.shell._open_buy,
                      bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0,
                      cursor="hand2", font=(T.FONT, 10, "bold"),
                      padx=14, pady=7).pack(side="left", padx=(8, 0))
        else:
            messagebox.showwarning(APP_NAME3,
                                   "Limite gratuite atteinte.\n\n" + limits_msg())

    def _online_worker(self, grid, q, done_cb=None, gen=0):
        """Cherche le logiciel EN LIGNE (10 000+ logiciels Windows).
        Version gratuite : limitée à quelques recherches/jour (catalogue
        local toujours disponible). Pro : illimité."""
        from catalog import limits
        if limits.online_blocked():
            self._show_limit_banner(grid, q, "recherche en ligne")
            if done_cb:
                done_cb()
            return
        limits.online_consume()
        from catalog import online_search
        results, err = online_search.search_online(q)

        def _show():
            try:
                if not grid.winfo_exists():
                    return
            except (tk.TclError, RuntimeError):
                return  # page fermée ou recherche remplacée : on abandonne
            if err:
                tk.Label(grid, text=f"⚠ {err}", bg=T.BG, fg=T.RED,
                         font=(T.FONT, 10)).pack(pady=16)
                return
            if not results:
                tk.Label(grid, text=f"Aucun logiciel trouvé pour « {q} » "
                                    "(ni dans le catalogue, ni en ligne).",
                         bg=T.BG, fg=T.MUTED, font=(T.FONT, 10)).pack(pady=24)
                return
            if getattr(grid, "_gen", gen) != gen:
                return  # une recherche plus récente a pris le relais
            holder = getattr(grid, "_hint_holder", None)
            if holder is not None and holder.winfo_exists():
                for w in holder.winfo_children():
                    w.destroy()
                tk.Label(holder, text=f"🌐 {len(results)} logiciels trouvés "
                                      f"EN LIGNE pour « {q} » — cliquez « Site "
                                      "officiel » pour télécharger chez "
                                      "l'éditeur.",
                         bg=T.BG, fg=T.GREEN, font=(T.FONT, 9, "bold"),
                         anchor="w").pack(fill="x", pady=(0, 6))
            self._fill_software_grid(grid, results)
        try:
            self.shell.after(0, _show)
        except RuntimeError:
            pass
        finally:
            if done_cb:
                try:
                    done_cb()
                except Exception:
                    pass

    def page_student(self, page):
        self._header(page, "Espace étudiant",
                     "Des packs prêts à installer pour réussir vos études.")
        s_outer, wrap = scrollable(page, T.BG)
        s_outer.pack(fill="both", expand=True, padx=(30, 20))
        for pack in packs_mod.PACKS:
            c = card(wrap)
            c.pack(fill="x", pady=(0, 14))
            inner = tk.Frame(c, bg=T.WHITE)
            inner.pack(fill="x", padx=T.CARD_PAD, pady=T.CARD_PAD)
            top = tk.Frame(inner, bg=T.WHITE)
            top.pack(fill="x")
            tk.Label(top, text=pack["icon"], bg=T.SKY, fg=T.NAVY,
                     font=(T.FONT, 16), width=3, height=1).pack(side="left", ipady=8)
            box = tk.Frame(top, bg=T.WHITE)
            box.pack(side="left", padx=(14, 0), fill="x", expand=True)
            tk.Label(box, text=pack["name"], bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
            d = tk.Label(box, text=pack["description"], bg=T.WHITE, fg=T.MUTED,
                         font=(T.FONT, 9), anchor="w", justify="left")
            d.pack(fill="x", pady=(2, 0))
            autowrap(d)
            items = tk.Frame(inner, bg=T.WHITE)
            items.pack(fill="x", pady=(12, 0))
            for s in packs_mod.pack_items(pack):
                pill(items, s.name, bg=T.SKY, fg=T.NAVY).pack(side="left",
                                                              padx=(0, 6))
            button(items, "Voir les logiciels du pack →",
                   lambda p=pack: self._open_pack(p),
                   kind="secondary").pack(side="right")

    def _open_pack(self, pack):
        """Affiche les logiciels du pack dans le catalogue correspondant."""
        first = packs_mod.pack_items(pack)
        if first:
            self.shell.show_page(first[0].category)

    # --------------------------------------------------------- Mises à jour
    def page_updates(self, page):
        self._header(page, "Mises à jour",
                     "Versions officielles consultées en direct — rien ne s'installe "
                     "sans votre accord.")

        # ---- Mise à jour de Johnson Download lui-même (core/updater existant)
        app_box = card(page)
        app_box.pack(fill="x", padx=30, pady=(0, 12))
        tk.Label(app_box, text="⟳  Johnson Download",
                 bg=T.WHITE, fg="#102c4a", font=(T.FONT, 12, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 4))
        self.app_ver_lbl = tk.Label(app_box, text="Vérification…", bg=T.WHITE,
                                    fg=T.MUTED, font=(T.FONT, 9), anchor="w")
        self.app_ver_lbl.pack(fill="x", padx=16)
        self.app_news_lbl = tk.Label(app_box, text="", bg=T.WHITE, fg=T.INK,
                                     font=(T.FONT, 9), wraplength=600,
                                     justify="left", anchor="w")
        self.app_news_lbl.pack(fill="x", padx=16, pady=(2, 8))
        row = tk.Frame(app_box, bg=T.WHITE)
        row.pack(fill="x", padx=16, pady=(0, 14))
        tk.Button(row, text="🔄 Vérifier maintenant", command=self._check_app_update,
                  bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=6).pack(side="left")
        if hasattr(self, "_app_dl_btn"):
            self._app_dl_btn.destroy()
        self._app_dl_btn = tk.Button(row, text="⬇ Installer la mise à jour",
                                     command=self._install_app_update,
                                     bg=T.GREEN, fg=T.WHITE, relief="flat",
                                     bd=0, cursor="hand2",
                                     font=(T.FONT, 9, "bold"), padx=12, pady=6,
                                     state="disabled")
        self._app_dl_btn.pack(side="left", padx=(8, 0))
        self._notify_lbl = tk.Label(app_box, text="", bg=T.WHITE, fg=T.MUTED,
                                    font=(T.FONT, 8), anchor="w")
        self._notify_lbl.pack(fill="x", padx=16, pady=(0, 10))

        # ---- Versions officielles du catalogue logiciel
        upd_outer, upd_body = scrollable(page, T.BG)
        upd_outer.pack(fill="both", expand=True, padx=(30, 20))
        box = card(upd_body)
        box.pack(fill="x", pady=(0, 30))
        tk.Label(box, text="⟳  Versions officielles du catalogue",
                 bg=T.WHITE, fg="#102c4a", font=(T.FONT, 12, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 6))

        self.upd_rows = {}
        for s in official.ALL:
            row = tk.Frame(box, bg=T.WHITE)
            row.pack(fill="x", padx=16, pady=6)
            self.logo_label(row, s, 40).pack(side="left")
            info = tk.Frame(row, bg=T.WHITE)
            info.pack(side="left", padx=(12, 0), fill="x", expand=True)
            tk.Label(info, text=s.name, bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 10, "bold"), anchor="w").pack(fill="x")
            ver_lbl = tk.Label(info, text="Vérification…", bg=T.WHITE,
                               fg=T.MUTED, font=(T.FONT, 8), anchor="w")
            ver_lbl.pack(fill="x")
            pill(row, "À vérifier", bg="#fdf3e0", fg=T.AMBER).pack(
                side="right", padx=6)
            tk.Button(row, text="Télécharger", command=lambda s=s:
                      self._download_software(s),
                      bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0,
                      cursor="hand2", font=(T.FONT, 9, "bold"),
                      padx=12, pady=5).pack(side="right")
            self.upd_rows[s.name] = ver_lbl
        tk.Label(box,
                 text="Les versions proviennent des serveurs officiels des éditeurs "
                      "(GitHub, python.org, nodejs.org…). Si un serveur est "
                      "indisponible, « À vérifier » s'affiche — aucune version "
                      "n'est inventée.",
                 bg=T.WHITE, fg=T.MUTED, font=(T.FONT, 8), wraplength=620,
                 justify="left", anchor="w").pack(fill="x", padx=16, pady=(8, 14))

        if checker:
            threading.Thread(target=self._check_versions, daemon=True).start()

    # --- Mise à jour de l'application (réutilise core/updater.py, §3.E)
    def _check_app_update(self):
        """Compare la version locale à la dernière release GitHub officielle."""
        try:
            from core.updater import compare_versions, get_latest_version
            import johnson_download3
            local = getattr(johnson_download3, "APP_VERSION", "3.0.0")
        except Exception:
            local = "3.0.0"
        self.app_ver_lbl.config(text="Vérification en ligne…", fg=T.MUTED)

        def worker():
            try:
                from core.updater import compare_versions, get_latest_version, release_url
                latest = get_latest_version()
            except Exception:
                latest = None

            def _show():
                if latest is None:
                    self.app_ver_lbl.config(
                        text=f"Version installée : {local} — serveur indisponible",
                        fg=T.AMBER)
                    return
                cmp = compare_versions(latest, local)
                if cmp > 0:
                    self.app_ver_lbl.config(
                        text=f"Version {latest} disponible (installée : {local})",
                        fg=T.GREEN)
                    self.app_news_lbl.config(
                        text="Consultez les nouveautés sur la page GitHub avant "
                             "d'installer. Le téléchargement provient du dépôt "
                             "officiel uniquement.")
                    self._app_dl_btn.config(state="normal")
                else:
                    self.app_ver_lbl.config(
                        text=f"✅ Vous êtes à jour (version {local})", fg=T.GREEN)
                    self._app_dl_btn.config(state="disabled")
            self.shell.after(0, _show)
        threading.Thread(target=worker, daemon=True).start()

    def _install_app_update(self):
        """Télécharge la mise à jour puis remplace l'exe au redémarrage.
        Réutilise core/updater.download_update + le script de relance déjà
        éprouvés en v2.9. Confirmation explicite (§3.E)."""
        if not messagebox.askyesno(
                "Johnson Download",
                "Télécharger et installer la mise à jour maintenant ?\n\n"
                "L'application se fermera et redémarrera automatiquement."):
            return
        self._notify_lbl.config(text="Téléchargement de la mise à jour…",
                                fg=T.BLUE)
        try:
            from core.updater import download_update
            import tempfile, subprocess, sys
            tmp_exe = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.exe")
            bat = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.bat")
        except Exception as e:
            self._notify_lbl.config(text=f"Erreur : {e}", fg=T.RED)
            return

        def worker():
            ok = False
            try:
                ok = download_update(tmp_exe)
            except Exception:
                ok = False

            def _done():
                if not ok:
                    self._notify_lbl.config(
                        text="Échec du téléchargement — réessayez plus tard.",
                        fg=T.RED)
                    return
                me = sys.executable if getattr(sys, "frozen", False) \
                    else os.path.abspath(sys.argv[0])
                with open(bat, "w", encoding="utf-8") as f:
                    f.write(
                        "@echo off\r\n"
                        "timeout /t 2 /nobreak >nul\r\n"
                        "taskkill /f /im \"Johnson Download.exe\" >nul 2>&1\r\n"
                        "timeout /t 1 /nobreak >nul\r\n"
                        f"copy /y \"{tmp_exe}\" \"{me}\" >nul\r\n"
                        f"start \"\" \"{me}\"\r\n"
                        f"del \"%~f0\"\r\n")
                subprocess.Popen(["cmd", "/c", bat],
                                 creationflags=subprocess.CREATE_NO_WINDOW)
                self.shell.after(300, self.shell.destroy)
            self.shell.after(0, _done)
        threading.Thread(target=worker, daemon=True).start()

    def _check_versions(self):
        for name in list(self.upd_rows):
            ver = checker.latest_version(name)

            def _show(n=name, v=ver):
                lbl = self.upd_rows.get(n)
                try:
                    if not lbl or not lbl.winfo_exists():
                        return
                except RuntimeError:
                    return
                if v:
                    lbl.config(text=f"Dernière version officielle : {v}",
                               fg=T.GREEN)
                else:
                    lbl.config(text="À vérifier (source indisponible)", fg=T.AMBER)
            self.shell.after(0, _show)

    # -------------------------------------------------------------- Guides
    def page_guides(self, page):
        self._header(page, "Guides d'installation",
                     "Pas-à-pas simples, écrits pour un débutant.")
        g_outer, box = scrollable(page, T.BG)
        g_outer.pack(fill="both", expand=True, padx=(30, 20))
        for s in official.ALL:
            c = card(box)
            c.pack(fill="x", pady=(0, 12))
            row = tk.Frame(c, bg=T.WHITE)
            row.pack(fill="x", padx=T.CARD_PAD, pady=14)
            self.logo_label(row, s, 44).pack(side="left")
            txt = tk.Frame(row, bg=T.WHITE)
            txt.pack(side="left", padx=(14, 0), fill="x", expand=True)
            tk.Label(txt, text=s.name, bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
            tk.Label(txt, text=s.tagline, bg=T.WHITE, fg=T.MUTED,
                     font=(T.FONT, 9), anchor="w").pack(fill="x", pady=(2, 0))
            button(row, "Voir le guide →", lambda s=s: self._open_guide(s),
                   kind="secondary").pack(side="right")

    def _open_guide(self, software):
        """Fenêtre guide avec les étapes + bouton 'Ouvrir l'installateur'
        APRÈS téléchargement uniquement — jamais d'exécution auto (§3.F)."""
        win = tk.Toplevel(self.shell)
        win.title(f"Guide — {software.name}")
        win.geometry("640x480")
        win.configure(bg=T.WHITE)
        head = tk.Frame(win, bg=T.WHITE)
        head.pack(fill="x", padx=22, pady=(18, 6))
        tk.Label(head, text=f"{software.icon}  Installer {software.name}",
                 bg=T.WHITE, fg="#102c4a", font=(T.FONT, 15, "bold")
                 ).pack(anchor="w")
        tk.Label(head, text=f"Site officiel : {software.site}", bg=T.WHITE,
                 fg=T.BLUE, font=(T.FONT, 9), cursor="hand2").pack(anchor="w")
        tk.Label(head, text="Source vérifiée · Téléchargement officiel",
                 bg=T.WHITE, fg=T.GREEN, font=(T.FONT, 8, "bold")
                 ).pack(anchor="w")
        body = tk.Frame(win, bg=T.WHITE)
        body.pack(fill="both", expand=True, padx=22, pady=8)
        for i, step in enumerate(guides.get(software.name), 1):
            tk.Label(body, text=step, bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 10), wraplength=560, justify="left",
                     anchor="w").pack(fill="x", pady=(6 if i > 1 else 0, 0))
        tk.Label(win, text="⚠ Johnson Download n'exécute jamais un installateur "
                           "automatiquement : vous ouvrez le fichier vous-même.",
                 bg=T.SKY, fg=T.AMBER, font=(T.FONT, 9), wraplength=560,
                 justify="left", anchor="w").pack(fill="x", padx=22, pady=(6, 4))
        row = tk.Frame(win, bg=T.WHITE)
        row.pack(fill="x", padx=22, pady=(4, 16))
        tk.Button(row, text="⬇ Télécharger depuis le site officiel",
                  command=lambda: self._download_software(software),
                  bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=14, pady=8).pack(side="left")
        tk.Button(row, text="Fermer", command=win.destroy,
                  bg=T.SKY, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10), padx=14, pady=8).pack(side="left",
                                                           padx=(8, 0))

    # ----------------------------------------------------------- Historique
    def page_history(self, page):
        self._header(page, "Historique",
                     "Tous vos téléchargements, enregistrés localement (SQLite).")
        box = card(page)
        box.pack(fill="both", expand=True, padx=30, pady=(6, 30))
        rows = self._load_history()
        if not rows:
            tk.Label(box, text="Aucun téléchargement pour l'instant.\n"
                               "Lancez un téléchargement et il apparaîtra ici.",
                     bg=T.WHITE, fg=T.MUTED, font=(T.FONT, 10),
                     justify="center").pack(expand=True)
            return
        for title, url, fmt, created in rows[:100]:
            r = tk.Frame(box, bg=T.WHITE)
            r.pack(fill="x", padx=14, pady=3)
            tk.Label(r, text="⇩", bg=T.WHITE, fg=T.BLUE,
                     font=(T.FONT, 10)).pack(side="left", padx=(0, 8))
            tk.Label(r, text=title[:60], bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 9, "bold"), anchor="w").pack(side="left")
            tk.Label(r, text=fmt or "", bg=T.WHITE, fg=T.MUTED,
                     font=(T.FONT, 8)).pack(side="right")

    def _load_history(self):
        try:
            from storage import db as store
            if hasattr(store, "history_list"):
                return store.history_list()
        except Exception:
            pass
        return []

    # ----------------------------------------------------------- Paramètres
    def page_settings(self, page):
        self._header(page, "Paramètres",
                     "Préférences de Johnson Download 3.0.")
        box = card(page)
        box.pack(fill="x", padx=30, pady=(6, 12))
        tk.Label(box, text="📁 Dossier de téléchargement", bg=T.WHITE,
                 fg="#102c4a", font=(T.FONT, 11, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 2))
        tk.Label(box, text=self.download_dir, bg=T.WHITE, fg=T.MUTED,
                 font=(T.FONT, 9), anchor="w").pack(fill="x", padx=16)
        tk.Button(box, text="Changer…", command=self._choose_dir,
                  bg=T.SKY, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=6).pack(
            anchor="w", padx=16, pady=(6, 14))

        box2 = card(page)
        box2.pack(fill="x", padx=30, pady=(0, 30))
        tk.Label(box2, text="Interface classique (v2.x)", bg=T.WHITE,
                 fg="#102c4a", font=(T.FONT, 11, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 2))
        tk.Label(box2, text="L'ancienne interface reste disponible : toutes les "
                            "fonctionnalités 2.x y sont intactes.",
                 bg=T.WHITE, fg=T.MUTED, font=(T.FONT, 9), wraplength=560,
                 justify="left", anchor="w").pack(fill="x", padx=16)
        tk.Button(box2, text="Ouvrir l'interface classique",
                  command=self._open_classic, bg=T.BLUE, fg=T.WHITE,
                  relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=14, pady=8).pack(
            anchor="w", padx=16, pady=(6, 14))

    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.download_dir)
        if d:
            self.download_dir = d
            self.shell.show_page("Paramètres")   # rafraîchit l'affichage

    def _open_classic(self):
        """Lance la fenêtre classique 2.x dans un Toplevel (pas un process)."""
        try:
            import johnson_download as jd
            app = jd.JohnsonDownload(tk.Toplevel(self.shell))
            self._notify(self.shell.content,
                         "Interface classique ouverte dans une nouvelle fenêtre.")
        except Exception as e:
            messagebox.showerror("Johnson Download",
                                 f"Impossible d'ouvrir l'interface classique : {e}")

    # ---------------------------------------------------- sous-onglets
    def _sub_history(self, parent):
        head = tk.Frame(parent, bg=T.BG)
        head.pack(fill="x")
        tk.Label(head, text="🕘  Historique des téléchargements", bg=T.BG,
                 fg=T.INK, font=(T.FONT, 12, "bold"), anchor="w").pack(
            side="left")
        tk.Label(head, text="🔍 Filtrer :", bg=T.BG, fg=T.MUTED,
                 font=(T.FONT, 9)).pack(side="left", padx=(18, 4))
        self.hist_search_var = tk.StringVar()
        he = tk.Entry(head, textvariable=self.hist_search_var, bg=T.WHITE,
                      fg=T.INK, relief="flat", font=(T.FONT, 9))
        he.pack(side="left", fill="x", expand=True, ipady=6)
        self.hist_search_var.trace_add("write", lambda *a: self._refresh_history())

        cols = ("title", "fmt", "url")
        table = tk.Frame(parent, bg=T.WHITE, highlightbackground=T.LINE,
                         highlightthickness=1)
        table.pack(fill="both", expand=True, pady=(8, 4))
        self.hist_tree = ttk.Treeview(table, columns=cols, show="headings",
                                      selectmode="browse", height=8)
        self.hist_tree.heading("title", text="Fichier")
        self.hist_tree.heading("fmt", text="Format")
        self.hist_tree.heading("url", text="Lien source")
        self.hist_tree.column("title", width=300, anchor="w")
        self.hist_tree.column("fmt", width=110, anchor="center")
        self.hist_tree.column("url", width=330, anchor="w")
        sb = ttk.Scrollbar(table, orient="vertical", command=self.hist_tree.yview)
        self.hist_tree.configure(yscrollcommand=sb.set)
        self.hist_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        act = tk.Frame(parent, bg=T.BG)
        act.pack(fill="x", pady=(6, 0))
        tk.Button(act, text="🛂 Passport", command=self._show_passport3,
                  bg="#fde7f1", fg="#c2185b", relief="flat", bd=0,
                  cursor="hand2", font=(T.FONT, 9, "bold"),
                  padx=12, pady=6).pack(side="right", padx=(6, 0))
        tk.Button(act, text="🔁 Retélécharger la sélection",
                  command=self._redownload3, bg=T.BLUE, fg=T.WHITE,
                  relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=6).pack(side="right")
        tk.Button(act, text="📤 Export CSV", command=self._export_history3,
                  bg=T.WHITE, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9), padx=12, pady=6).pack(side="right",
                                                          padx=(6, 0))
        tk.Button(act, text="🗑 Vider", command=self._clear_history3,
                  bg=T.WHITE, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9), padx=12, pady=6).pack(side="right",
                                                          padx=(6, 0))
        self._refresh_history()

    def _sub_automation(self, parent):
        tk.Label(parent, text="⚙  Automation Studio", bg=T.BG, fg=T.INK,
                 font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(parent, text="Règles « Quand un téléchargement se termine → "
                              "action ».", bg=T.BG, fg=T.MUTED,
                 font=(T.FONT, 9), anchor="w").pack(fill="x", pady=(2, 8))
        acols = ("name", "desc", "state")
        atable = tk.Frame(parent, bg=T.WHITE, highlightbackground=T.LINE,
                          highlightthickness=1)
        atable.pack(fill="both", expand=True)
        self.auto_tree = ttk.Treeview(atable, columns=acols, show="headings",
                                      selectmode="browse", height=7)
        self.auto_tree.heading("name", text="Règle")
        self.auto_tree.heading("desc", text="Action")
        self.auto_tree.heading("state", text="État")
        self.auto_tree.column("name", width=230, anchor="w")
        self.auto_tree.column("desc", width=340, anchor="w")
        self.auto_tree.column("state", width=110, anchor="center")
        asb = ttk.Scrollbar(atable, orient="vertical",
                            command=self.auto_tree.yview)
        self.auto_tree.configure(yscrollcommand=asb.set)
        self.auto_tree.pack(side="left", fill="both", expand=True)
        asb.pack(side="right", fill="y")
        arow = tk.Frame(parent, bg=T.BG)
        arow.pack(fill="x", pady=(8, 0))
        tk.Button(arow, text="▶ / ⏸ Basculer", command=self._toggle_rule3,
                  bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9, "bold"), padx=12, pady=6).pack(side="right",
                                                                  padx=(6, 0))
        tk.Button(arow, text="↺ Réinitialiser", command=self._reset_rules3,
                  bg=T.WHITE, fg=T.NAVY, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 9), padx=12, pady=6).pack(side="right")
        self._refresh_automation3()

    def _sub_search(self, parent):
        """Recherche intégrée (moteur v2.x) : résultats en cartes + pagination."""
        srow = tk.Frame(parent, bg=T.BG)
        srow.pack(fill="x")
        tk.Label(srow, text="⌕", bg=T.BG, fg=T.BLUE,
                 font=(T.FONT, 16)).pack(side="left", padx=(0, 8))
        self.search_var2 = tk.StringVar()
        se = tk.Entry(srow, textvariable=self.search_var2, bg=T.WHITE, fg=T.INK,
                      relief="flat", font=(T.FONT, 11), insertbackground=T.INK,
                      highlightthickness=1, highlightbackground=T.LINE,
                      highlightcolor=T.BLUE)
        se.pack(side="left", fill="x", expand=True, ipady=8)
        se.bind("<Return>", lambda e: self._media_search2(0))
        self.source_var2 = tk.StringVar(value="Tout (toutes plateformes)")
        src = tk.OptionMenu(srow, self.source_var2,
                            "Tout (toutes plateformes)", "YouTube",
                            "SoundCloud (musique)")
        src.config(bg=T.WHITE, fg=T.NAVY, font=(T.FONT, 9), relief="flat",
                   cursor="hand2", highlightthickness=1,
                   highlightbackground=T.LINE)
        src.pack(side="left", padx=(10, 0), ipady=3)
        button(srow, "Rechercher", lambda: self._media_search2(0),
               pady=8).pack(side="left", padx=(10, 0))
        self.search_info2 = tk.Label(parent, text="", bg=T.BG, fg=T.MUTED,
                                     font=(T.FONT, 9), anchor="w")
        self.search_info2.pack(fill="x", pady=(10, 6))
        souter, sin = scrollable(parent, T.BG)
        souter.pack(fill="both", expand=True)
        self.mr_sub = MediaResults(self.shell, sin, self._dl_result2,
                                   self._view_result, self.loader)
        self.mr_sub.widget.pack(fill="x")
        self.pages2 = tk.Frame(sin, bg=T.BG)
        self.pages2.pack(fill="x", pady=(4, 12))
        self._media_results2 = []

    def _media_search2(self, page_num):
        q = self.search_var2.get().strip()
        if not q:
            return
        if q.startswith("http"):
            self.dl_url.delete(0, "end")
            self.dl_url.insert(0, q)
            self._show_sub("Télécharger un lien")
            self._download_from_entry()
            return
        self.search_info2.config(text=f"Recherche de « {q} »…", fg=T.MUTED)
        self.mr_sub.clear()
        threading.Thread(target=self._media_worker2,
                         args=(q, self.source_var2.get(), page_num),
                         daemon=True).start()

    def _media_worker2(self, q, source, page_num):
        from johnson_download import search_media
        results, err = search_media(q, source, page_num)

        def _show():
            try:
                if not self.mr_sub.widget.winfo_exists():
                    return
            except (tk.TclError, RuntimeError):
                return
            if err:
                self.search_info2.config(
                    text=f"⚠ Recherche échouée ({err[:50]}) — vérifiez la connexion.",
                    fg=T.RED)
                return
            self._media_results2 = results
            self._render_media2(q, page_num)
        try:
            self.shell.after(0, _show)
        except RuntimeError:
            pass

    def _render_media2(self, q, page_num):
        for w in self.pages2.winfo_children():
            w.destroy()
        results = self._media_results2
        if not results:
            self.mr_sub.clear()
            self.search_info2.config(text=f"Aucun résultat pour « {q} ».",
                                     fg=T.MUTED)
            return
        self.search_info2.config(
            text=f"{len(results)} résultats pour « {q} » — clic sur « Télécharger » "
                 "pour choisir un résultat.", fg=T.GREEN)
        self.mr_sub.show(results)
        self._pager(self.pages2, page_num, self._media_search2)

    def _dl_result2(self, r):
        self._show_sub("Télécharger un lien")
        self.dl_url.delete(0, "end")
        self.dl_url.insert(0, r["url"])
        self._download_from_entry()

    # ------------------------------------------------- actions téléchargement
    def _paste_clipboard3(self):
        try:
            text = self.shell.clipboard_get().strip()
        except tk.TclError:
            self.dl_status.config(text="Presse-papiers vide.", fg=T.MUTED)
            return
        self.dl_url.delete(0, "end")
        self.dl_url.insert(0, text)
        self.dl_status.config(text="Lien collé : " + text[:80], fg=T.MUTED)

    def _inspect_link3(self):
        """Link Inspector v2.x (CDC §5.2) : analyse avant téléchargement."""
        url = self.dl_url.get().strip()
        if not url.startswith("http"):
            messagebox.showwarning(APP_NAME3, "Collez d'abord un lien à analyser.")
            return
        try:
            from core.inspector import human_size, inspect_url
        except Exception as e:
            messagebox.showerror(APP_NAME3, f"Inspecteur indisponible : {e}")
            return
        self.dl_status.config(text="Analyse du lien…", fg=T.MUTED)

        def worker():
            try:
                info = inspect_url(url)
            except Exception as e:
                info = {"error": str(e), "ok": False}

            def _show():
                if not info.get("ok"):
                    messagebox.showerror("🔍 Link Inspector",
                                         f"Analyse impossible : "
                                         f"{info.get('error', 'inaccessible')}")
                    return
                lines = [f"Domaine : {info.get('domain', '—')}",
                         f"Protocole : {info.get('protocol', '—')}",
                         f"Type : {info.get('kind') or info.get('content_type') or 'inconnu'}",
                         f"Fichier annoncé : {info.get('filename') or '—'}",
                         f"Taille annoncée : {human_size(info.get('size') or 0) or 'inconnue'}",
                         f"Redirections : {info.get('redirects', 0)}",
                         "État : ✅ accessible"]
                for w in info.get("warnings", []):
                    lines.append("⚠ " + w)
                messagebox.showinfo("🔍 Link Inspector", "\n".join(lines))
            try:
                self.shell.after(0, _show)
            except RuntimeError:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _open_dir3(self):
        os.makedirs(self.download_dir, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(self.download_dir)
        else:
            webbrowser.open("file://" + self.download_dir)
    def _download_software(self, software):
        """Télécharge depuis la source officielle, avec validation sécurité.
        Version gratuite : 3 logiciels/jour (Pro : illimité)."""
        if not HAS_MODULES:
            webbrowser.open(software.site)
            return
        from catalog import limits
        if limits.soft_blocked():
            if messagebox.askyesno(
                    APP_NAME3,
                    "⭐ Limite gratuite atteinte : "
                    f"{FREE_SOFT_DAILY} logiciels par jour.\n\n"
                    + limits_msg()):
                self.shell._open_pro()
            return
        try:
            url = validate_url(software.url)
        except Exception as e:
            messagebox.showwarning("Johnson Download",
                                   f"Lien refusé par la sécurité : {e}")
            return
        limits.soft_consume()
        left = limits.soft_left()
        dest = os.path.join(self.download_dir,
                            os.path.basename(url.split("?")[0]) or "setup.exe")
        self._notify(self.shell.content,
                     f"Téléchargement de {software.name} depuis la source "
                     f"officielle… ({left} téléchargement(s) restant(s) "
                     "aujourd'hui en version gratuite)")
        threading.Thread(target=self._dl_file_worker,
                         args=(software, url, dest), daemon=True).start()

    def _dl_file_worker(self, software, url, dest):
        import requests as rq
        try:
            with rq.get(url, headers={"User-Agent": "JohnsonDownload/3.0"},
                        stream=True, timeout=30, allow_redirects=True) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(1024 * 256):
                        if chunk:
                            f.write(chunk)
            self.shell.after(0, lambda: self._notify(
                self.shell.content,
                f"✅ {software.name} téléchargé : {os.path.basename(dest)}"))
        except Exception as e:
            self.shell.after(0, lambda msg=str(e): self._notify(
                self.shell.content,
                f"⚠ {software.name} : {msg}"))

    def _open_site(self, software):
        webbrowser.open(software.site)
