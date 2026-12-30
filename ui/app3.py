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
from tkinter import filedialog, messagebox

from ui import theme3 as T
from ui.widgets import card, pill, software_card, stat, toast
from catalog import official, packs as packs_mod, guides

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


class App3:
    """Contrôleur des pages de l'interface 3.0."""

    def __init__(self, shell):
        self.shell = shell
        self.download_dir = DEFAULT_DIR
        self.catalog_versions = {}   # name -> version trouvée (ou None)
        os.makedirs(self.download_dir, exist_ok=True)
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
            "Retrouvez vos téléchargements, logiciels et outils au même endroit.",
            ("＋ Nouveau téléchargement",
             lambda: self.shell.show_page("Téléchargements")))

        # Recherche globale (Ctrl+K géré par le shell)
        srow = tk.Frame(page, bg=T.BG)
        srow.pack(fill="x", padx=30)
        self.search_var = tk.StringVar()
        se = tk.Entry(srow, textvariable=self.search_var,
                      bg=T.WHITE, fg=T.INK, relief="flat", bd=0,
                      font=(T.FONT, 11), highlightthickness=1,
                      highlightbackground=T.LINE, highlightcolor=T.BLUE)
        se.pack(side="left", fill="x", expand=True, ipady=9)
        self._search_entry = se
        se.insert(0, "")
        se.bind("<Return>", lambda e: self._global_search())
        tk.Label(srow, text="Ctrl + K", bg=T.WHITE, fg=T.MUTED,
                 font=(T.FONT, 8)).pack(side="left", padx=(0, 10))

        # Stats
        stats = tk.Frame(page, bg=T.BG)
        stats.pack(fill="x", padx=30, pady=14)
        n_software = len(official.ALL)
        for icon, value, label in [
                ("⇩", "—", "Téléchargements actifs"),
                ("▣", str(n_software), "Logiciels au catalogue"),
                ("⟳", "✓", "Versions vérifiées en ligne")]:
            stat(stats, icon, value, label).pack(side="left", padx=(0, 12),
                                                 fill="x", expand=True)

        # Logiciels populaires (4 premières cartes)
        tk.Label(page, text="Logiciels populaires", bg=T.BG, fg="#102c4a",
                 font=(T.FONT, 13, "bold"), anchor="w").pack(
            fill="x", padx=30, pady=(4, 8))
        grid = tk.Frame(page, bg=T.BG)
        grid.pack(fill="x", padx=30)
        for s in official.ALL[:4]:
            c = software_card(grid, s, self._download_software,
                              self._open_guide, self._open_site)
            c.pack(side="left", anchor="n", padx=(0, 12), fill="x", expand=True)

    def _global_search(self):
        q = self.search_var.get()
        self.shell.show_page("Applications")
        page = self.shell.pages.get("Applications")
        if page and hasattr(self, "_catalog_search_vars"):
            var = self._catalog_search_vars.get(page)
            if var is not None:
                var.set(q)
                self._refresh_catalog(page)

    # ------------------------------------------------------- Téléchargements
    def page_downloads(self, page):
        self._header(page, "Téléchargements",
                     "Médias, fichiers et logiciels — file d'attente et progression.",
                     ("＋ Nouveau lien", self._ask_new_download))
        box = card(page)
        box.pack(fill="both", expand=True, padx=30, pady=(6, 30))
        tk.Label(box, text="⇩  Moteur de téléchargement",
                 bg=T.WHITE, fg="#102c4a",
                 font=(T.FONT, 12, "bold"), anchor="w").pack(
            fill="x", padx=16, pady=(14, 2))
        tk.Label(box,
                 text="L'onglet Téléchargements réutilise le moteur complet de\n"
                      "Johnson Download (yt-dlp : vidéos, MP3, playlists, liens\n"
                      "directs, reprise, sécurité anti-SSRF).\n\n"
                      "Collez un lien, choisissez le format, lancez — la file\n"
                      "d'attente, l'historique et les règles d'automation restent\n"
                      "identiques à la version 2.x.",
                 bg=T.WHITE, fg=T.MUTED, font=(T.FONT, 10), justify="left",
                 anchor="w").pack(fill="x", padx=16, pady=8)

        # Champ lien + bouton (téléchargement direct par le moteur existant)
        row = tk.Frame(box, bg=T.WHITE)
        row.pack(fill="x", padx=16, pady=(4, 16))
        self.dl_url = tk.Entry(row, bg=T.SKY, fg=T.INK, relief="flat",
                               font=(T.FONT, 10))
        self.dl_url.pack(side="left", fill="x", expand=True, ipady=8)
        self.dl_url.insert(0, "https:// …")
        self.dl_url.bind("<FocusIn>", self._clear_url_placeholder)
        tk.Button(row, text="Télécharger", command=self._download_from_entry,
                  bg=T.BLUE, fg=T.WHITE, relief="flat", bd=0, cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=16, pady=8).pack(
            side="left", padx=(10, 0))

        self.dl_status = tk.Label(box, text="", bg=T.WHITE, fg=T.MUTED,
                                  font=(T.FONT, 9), anchor="w", wraplength=600,
                                  justify="left")
        self.dl_status.pack(fill="x", padx=16, pady=(0, 14))

    def _clear_url_placeholder(self, event):
        if self.dl_url.get().startswith("https:// …"):
            self.dl_url.delete(0, "end")

    def _download_from_entry(self):
        url = self.dl_url.get().strip()
        if not url.startswith("http"):
            self.dl_status.config(text="⚠ Collez un lien valide (http/https).",
                                  fg=T.RED)
            return
        if HAS_MODULES:
            try:
                url = validate_url(url)   # sécurité anti-SSRF du projet
            except Exception as e:
                self.dl_status.config(text=f"⚠ Lien refusé : {e}", fg=T.RED)
                return
        self.dl_status.config(
            text="Téléchargement lancé via le moteur Johnson Download…\n"
                 "Voir la fenêtre classique pour la progression détaillée.",
            fg=T.GREEN)
        threading.Thread(target=self._dl_worker, args=(url,),
                         daemon=True).start()

    def _dl_worker(self, url):
        try:
            from johnson_download import (FMT_BEST, build_ytdlp_opts,
                                          find_ffmpeg)
            import yt_dlp
            ffmpeg = find_ffmpeg()

            def hook(d):
                if d["status"] == "downloading":
                    total = d.get("total_bytes") or d.get(
                        "total_bytes_estimate") or 0
                    done = d.get("downloaded_bytes", 0)
                    if total:
                        pct = done / total * 100
                        self.shell.after(0, lambda p=pct: self.dl_status.config(
                            text=f"Téléchargement… {p:.0f} %", fg=T.BLUE))

            opts = build_ytdlp_opts(FMT_BEST, self.download_dir, ffmpeg, hook,
                                    pro=True, url=url)
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
            title = (info or {}).get("title", "fichier")
            self.shell.after(0, lambda: self.dl_status.config(
                text=f"✅ Téléchargé : {title}", fg=T.GREEN))
        except Exception as e:
            self.shell.after(0, lambda: self.dl_status.config(
                text=f"⚠ Erreur : {e}", fg=T.RED))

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
        row.pack(fill="x", padx=30, pady=(0, 10))
        var = tk.StringVar()
        self._catalog_search_vars = getattr(self, "_catalog_search_vars", {})
        self._catalog_search_vars[page] = var
        se = tk.Entry(row, textvariable=var, bg=T.WHITE, fg=T.INK,
                      relief="flat", font=(T.FONT, 10), highlightthickness=1,
                      highlightbackground=T.LINE, highlightcolor=T.BLUE)
        se.pack(side="left", fill="x", expand=True, ipady=8)
        se.insert(0, "")
        var.trace_add("write", lambda *a: self._refresh_catalog(page))

        self._catalog_grid = getattr(self, "_catalog_grid", {})
        self._catalog_grid[page] = self._build_catalog_grid(page, items)
        self._refresh_catalog(page)

    def _build_catalog_grid(self, page, items):
        grid = tk.Frame(page, bg=T.BG)
        grid.pack(fill="x", padx=30, pady=(0, 20))
        self._fill_catalog_grid(grid, items)
        return grid

    def _fill_catalog_grid(self, grid, items):
        for s in items:
            c = software_card(grid, s, self._download_software,
                              self._open_guide, self._open_site)
            c.pack(side="left", anchor="n", padx=(0, 12), pady=(0, 12),
                   fill="x", expand=True)

    def _refresh_catalog(self, page):
        var = self._catalog_search_vars.get(page)
        grid = self._catalog_grid.get(page)
        if not var or not grid:
            return
        for w in grid.winfo_children():
            w.destroy()
        self._fill_catalog_grid(grid, official.search(var.get()))

    def page_student(self, page):
        self._header(page, "Espace étudiant",
                     "Des packs prêts à installer pour réussir vos études.")
        wrap = tk.Frame(page, bg=T.BG)
        wrap.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        for pack in packs_mod.PACKS:
            c = card(wrap)
            c.pack(fill="x", pady=(0, 12))
            top = tk.Frame(c, bg=T.WHITE)
            top.pack(fill="x", padx=16, pady=(12, 4))
            tk.Label(top, text=pack["icon"], bg=T.SKY, fg=T.NAVY,
                     font=(T.FONT, 14), width=4, height=2).pack(side="left")
            box = tk.Frame(top, bg=T.WHITE)
            box.pack(side="left", padx=(12, 0), fill="x", expand=True)
            tk.Label(box, text=pack["name"], bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
            tk.Label(box, text=pack["description"], bg=T.WHITE, fg=T.MUTED,
                     font=(T.FONT, 9), anchor="w", wraplength=520,
                     justify="left").pack(fill="x")
            items = tk.Frame(c, bg=T.WHITE)
            items.pack(fill="x", padx=16, pady=(4, 12))
            for s in packs_mod.pack_items(pack):
                pill(items, f"{s.icon} {s.name}", bg=T.SKY,
                     fg=T.NAVY).pack(side="left", padx=(0, 6))
            tk.Button(items, text="Voir les logiciels du pack →",
                      command=lambda p=pack: self._open_pack(p),
                      bg=T.WHITE, fg=T.BLUE, relief="flat", bd=0,
                      cursor="hand2", font=(T.FONT, 9, "bold")
                      ).pack(side="right")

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
        box = card(page)
        box.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        tk.Label(box, text="⟳  Versions officielles du catalogue",
                 bg=T.WHITE, fg="#102c4a", font=(T.FONT, 12, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 6))

        self.upd_rows = {}
        for s in official.ALL:
            row = tk.Frame(box, bg=T.WHITE)
            row.pack(fill="x", padx=16, pady=4)
            tk.Label(row, text=s.icon, bg=T.SKY, fg=T.NAVY,
                     font=(T.FONT, 11), width=3, height=1).pack(side="left")
            info = tk.Frame(row, bg=T.WHITE)
            info.pack(side="left", padx=(10, 0), fill="x", expand=True)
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
        box = tk.Frame(page, bg=T.BG)
        box.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        for s in official.ALL:
            c = card(box)
            c.pack(fill="x", pady=(0, 10))
            head = tk.Frame(c, bg=T.WHITE)
            head.pack(fill="x", padx=16, pady=(12, 4))
            tk.Label(head, text=f"{s.icon}  {s.name}", bg=T.WHITE, fg=T.INK,
                     font=(T.FONT, 11, "bold"), anchor="w").pack(side="left")
            tk.Button(head, text="Voir le guide →", command=lambda s=s:
                      self._open_guide(s),
                      bg=T.WHITE, fg=T.BLUE, relief="flat", bd=0,
                      cursor="hand2", font=(T.FONT, 9, "bold")
                      ).pack(side="right")
            tk.Label(c, text=s.tagline, bg=T.WHITE, fg=T.MUTED,
                     font=(T.FONT, 9), anchor="w").pack(fill="x", padx=16,
                                                        pady=(0, 12))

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

    # ------------------------------------------------- actions téléchargement
    def _download_software(self, software):
        """Télécharge depuis la source officielle, avec validation sécurité."""
        if not HAS_MODULES:
            webbrowser.open(software.site)
            return
        try:
            url = validate_url(software.url)
        except Exception as e:
            messagebox.showwarning("Johnson Download",
                                   f"Lien refusé par la sécurité : {e}")
            return
        dest = os.path.join(self.download_dir,
                            os.path.basename(url.split("?")[0]) or "setup.exe")
        self._notify(self.shell.content,
                     f"Téléchargement de {software.name} depuis la source officielle…")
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
            self.shell.after(0, lambda: self._notify(
                self.shell.content,
                f"⚠ {software.name} : {e}"))

    def _open_site(self, software):
        webbrowser.open(software.site)
