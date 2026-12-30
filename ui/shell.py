# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/shell.py
Le « shell » : fenêtre avec sidebar FIXE à gauche et zone de contenu à droite.
Seul le contenu change (pages empilées + tkraise), la sidebar ne se reconstruit
jamais — conforme à la maquette et à la demande du développeur.
"""
import os
import webbrowser
import tkinter as tk
from tkinter import messagebox
from ui import theme3 as T

# Logo officiel de Johnson Download (lémurien) — affiché dans la sidebar
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_PATH = os.path.join(BASE_DIR, "assets", "logo.png")


class Shell(tk.Tk):
    """Fenêtre principale v3.0 : sidebar fixe + conteneur de pages."""

    def __init__(self):
        super().__init__()
        self.title("Johnson Download 3.0")
        self.geometry("1180x900")
        self.minsize(980, 700)
        self.configure(bg=T.BG)
        # Boutons plats sans cadre parasite (le cadre gris/blanc de Windows)
        self.option_add("*Button.highlightThickness", 0)
        # Icône de fenêtre = logo officiel
        ico = os.path.join(BASE_DIR, "assets", "johnson.ico")
        if os.path.exists(ico):
            try:
                self.iconbitmap(ico)
            except Exception:
                pass

        # --- Sidebar (créée UNE seule fois, jamais détruite)
        self.sidebar = tk.Frame(self, bg=T.NAVY, width=248)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # --- Zone de contenu : conteneur unique, pages empilées dedans
        self.content = tk.Frame(self, bg=T.BG)
        self.content.pack(side="left", fill="both", expand=True)

        # --- Topbar : fil d'Ariane + boutons d'action + logo (pas de profil)
        topbar = tk.Frame(self.content, bg=T.WHITE, height=64)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        inner = tk.Frame(topbar, bg=T.WHITE)
        inner.pack(fill="both", expand=True, padx=30)
        self._tb_prefix = tk.Label(inner, text="Johnson Download", bg=T.WHITE,
                                   fg=T.MUTED, font=(T.FONT, 10))
        self._tb_prefix.pack(side="left")
        self.crumb = tk.Label(inner, text="Accueil", bg=T.WHITE, fg=T.INK,
                              font=(T.FONT, 10, "bold"))
        self.crumb.pack(side="left", padx=(4, 0))

        def tbtn(text, cmd, bg=T.SKY, fg=T.NAVY):
            return tk.Button(inner, text=text, command=cmd, bg=bg, fg=fg,
                             relief="flat", bd=0, cursor="hand2",
                             activebackground=bg, activeforeground=fg,
                             font=(T.FONT, 9, "bold"), padx=11, pady=6)
        # Passer Pro (visible si pas déjà Pro)
        self.pro_btn = tbtn("⭐ Passer Pro", self._open_pro)
        self.pro_btn.pack(side="right", pady=14)
        # Soutenir
        tbtn("💖 Soutenir", self._open_support, bg="#fde7f1",
             fg="#c2185b").pack(side="right", padx=(0, 8), pady=14)
        # Mise à jour
        tbtn("🔄 Mise à jour", self._check_update_top).pack(
            side="right", padx=(0, 8), pady=14)
        # Connexion / compte (création de compte possible)
        self.account_btn = tbtn("👤 Connexion", self._open_account,
                                bg=T.SKY, fg=T.NAVY)
        self.account_btn.pack(side="right", padx=(0, 8), pady=14)

        # Fenêtre étroite : on masque « Johnson Download » devant le fil
        # d'Ariane pour que les 4 boutons restent entièrement visibles.
        self._tb_compact = False

        def _topbar_resize(e):
            compact = e.width < 940
            if compact == self._tb_compact:
                return
            self._tb_compact = compact
            if compact:
                self._tb_prefix.pack_forget()
            else:
                self._tb_prefix.pack(side="left", before=self.crumb)
        topbar.bind("<Configure>", _topbar_resize)

        # Conteneur des pages : sous la topbar
        self.pages_container = tk.Frame(self.content, bg=T.BG)
        self.pages_container.pack(fill="both", expand=True)

        self.pages = {}          # nom -> Frame (créées par register_page)
        self.page_builders = {}  # nom -> fonction qui remplit la page
        self.nav_buttons = {}
        self.current_page = None

    # ------------------------------------------------------------------ sidebar
    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=T.NAVY)
        brand.pack(fill="x", padx=10, pady=(18, 22))
        # Logo officiel (lémurien) au lieu de la lettre « J »
        self._logo_img = None
        if os.path.exists(LOGO_PATH):
            try:
                from PIL import Image, ImageTk
                img = Image.open(LOGO_PATH).resize((38, 38), Image.LANCZOS)
                self._logo_img = ImageTk.PhotoImage(img)
                mark = tk.Label(brand, image=self._logo_img, bg=T.WHITE)
                mark.pack(side="left")
            except Exception:
                mark = None
        if self._logo_img is None:
            mark = tk.Label(brand, text="J", bg=T.WHITE, fg=T.NAVY,
                            font=(T.FONT, 17, "bold"), width=3, height=1)
            mark.pack(side="left")
        txt = tk.Frame(brand, bg=T.NAVY)
        txt.pack(side="left", padx=(10, 0))
        tk.Label(txt, text="Johnson Download", bg=T.NAVY, fg=T.WHITE,
                 font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(txt, text="Version 3.0", bg=T.NAVY, fg="#b9d7f1",
                 font=(T.FONT, 9), anchor="w").pack(fill="x")

        groups = [
            ("Espace principal", ["Accueil", "Téléchargements"]),
            ("Découvrir", ["Applications", "Développement", "Espace étudiant"]),
            ("Suivi", ["Mises à jour", "Guides", "Historique"]),
            ("Préférences", ["Paramètres"]),
        ]
        self.nav_buttons = {}
        for label, names in groups:
            tk.Label(self.sidebar, text=label.upper(), bg=T.NAVY, fg="#9fc4e6",
                     font=(T.FONT, 8, "bold"), anchor="w",
                     padx=12).pack(fill="x", pady=(10, 3))
            for name in names:
                b = tk.Button(
                    self.sidebar, text=f" {T.ICONS[name]}  {name}",
                    bg=T.NAVY, fg="#dceafa", activebackground=T.NAVY_HOVER,
                    activeforeground=T.WHITE, relief="flat", bd=0,
                    font=(T.FONT, 10), cursor="hand2", anchor="w", padx=12,
                    pady=8,
                    command=lambda n=name: self.show_page(n))
                b.pack(fill="x", padx=8, pady=1)
                b.bind("<Enter>", lambda e, bb=b: bb["bg"] != T.NAVY_HOVER
                       and bb.config(bg=T.NAVY_HOVER))
                b.bind("<Leave>", lambda e, bb=b, n=name:
                       bb.config(bg=T.NAVY_HOVER if n == self.current_page
                                 else T.NAVY))
                self.nav_buttons[name] = b

        tk.Label(self.sidebar, text="Simple · Pratique · Accessible",
                 bg=T.NAVY, fg="#a9c8e4", font=(T.FONT, 8),
                 pady=10).pack(side="bottom", fill="x")

    # ------------------------------------------------------------------ pages
    def register_page(self, name, builder):
        """Enregistre une page. `builder(page_frame)` est appelé au 1er affichage
        uniquement (construction paresseuse : démarrage rapide)."""
        self.page_builders[name] = builder

    def show_page(self, name):
        """Affiche une page sans toucher à la sidebar ni aux autres pages."""
        if name not in self.page_builders:
            return
        if name not in self.pages:
            frame = tk.Frame(self.pages_container, bg=T.BG)
            frame.place(x=0, y=0, relwidth=1, relheight=1)
            self.page_builders[name](frame)
            self.pages[name] = frame
        self.pages[name].tkraise()
        prev = self.current_page
        self.current_page = name
        # état visuel de la navigation (survol corrigé aussi)
        for n, b in self.nav_buttons.items():
            b.config(bg=T.NAVY_HOVER if n == name else T.NAVY)
        if hasattr(self, "crumb"):
            self.crumb.config(text=name)

    # ------------------------------------------------------------ actions topbar
    def _open_pro(self):
        """Licence Pro v2.x (clé signée Ed25519) — réutilisé tel quel."""
        try:
            import licensing
            win = tk.Toplevel(self)
            win.title("Licence Pro")
            win.configure(bg=T.BG)
            win.geometry("540x340")
            win.transient(self)
            win.grab_set()
            pad = tk.Frame(win, bg=T.BG)
            pad.pack(fill="both", expand=True, padx=20, pady=16)
            info = licensing.license_info()
            if info:
                tk.Label(pad, text="⭐ Johnson Download Pro est activé", bg=T.BG,
                         fg=T.GREEN, font=(T.FONT, 13, "bold")).pack(anchor="w")
                tk.Label(pad, text=f"Licence : {info.get('e', '')} (émise le "
                                   f"{info.get('i', '')})", bg=T.BG, fg=T.MUTED,
                         font=(T.FONT, 10)).pack(anchor="w", pady=(6, 0))
                tk.Button(pad, text="Fermer", command=win.destroy, bg=T.SKY,
                          fg=T.NAVY, relief="flat", padx=14, pady=6
                          ).pack(anchor="w", pady=16)
                return
            tk.Label(pad, text="Passez à Pro — paiement unique, licence à vie",
                     bg=T.BG, fg=T.NAVY, font=(T.FONT, 13, "bold")
                     ).pack(anchor="w")
            tk.Label(pad, text="• File d'attente illimitée (gratuit : 3)\n"
                               "• Vitesse illimitée + 3 téléchargements en parallèle\n"
                               "• Qualité jusqu'à la 4K et MP3 320 kbps\n"
                               "• Playlists et albums complets",
                     bg=T.BG, fg=T.INK, font=(T.FONT, 10), justify="left"
                     ).pack(anchor="w", pady=(8, 10))
            tk.Label(pad, text="Collez votre clé de licence :", bg=T.BG,
                     fg=T.MUTED, font=(T.FONT, 10)).pack(anchor="w")
            entry = tk.Entry(pad, font=("Consolas", 10), bg=T.WHITE, fg=T.INK,
                             relief="flat")
            entry.pack(fill="x", ipady=6, pady=(4, 8))
            msg = tk.Label(pad, text="", bg=T.BG, fg=T.RED, font=(T.FONT, 9),
                           wraplength=480, justify="left", anchor="w")
            msg.pack(anchor="w")

            def activate():
                if licensing.save_license(entry.get()):
                    self.pro_btn.config(text="⭐ Pro activé", bg=T.GREEN,
                                        fg=T.WHITE)
                    messagebox.showinfo("Johnson Download",
                                        "Merci ! Pro est activé. ⭐")
                    win.destroy()
                else:
                    msg.config(text="Clé invalide. Vérifiez qu'elle est copiée "
                                    "en entier.")
            row = tk.Frame(pad, bg=T.BG)
            row.pack(anchor="w", pady=10)
            tk.Button(row, text="✅ Activer", command=activate, bg=T.GREEN,
                      fg=T.WHITE, relief="flat", cursor="hand2",
                      font=(T.FONT, 10, "bold"), padx=14, pady=7
                      ).pack(side="left")
            tk.Button(row, text="🛒 Acheter Pro", command=self._open_buy,
                      bg=T.BLUE, fg=T.WHITE, relief="flat", cursor="hand2",
                      font=(T.FONT, 10, "bold"), padx=14, pady=7
                      ).pack(side="left", padx=(8, 0))
        except Exception as e:
            messagebox.showerror("Johnson Download",
                                 f"Module de licence indisponible : {e}")

    def _open_buy(self):
        """Page de vente Pro (locale ou message avec contacts)."""
        import webbrowser as wb
        local = os.path.join(BASE_DIR, "docs", "page-pro.html")
        if os.path.exists(local):
            wb.open("file:///" + os.path.abspath(local).replace("\\", "/"))
        else:
            messagebox.showinfo(
                "Johnson Download",
                "Pour acheter Johnson Download Pro :\n\n"
                "MVola / Orange Money : 034 37 371 79\n"
                "PayPal : jonhsonratsimbaherison@gmail.com")

    def _open_support(self):
        """Fenêtre Soutenir (numéro MVola + PayPal) — même esprit que v2.x."""
        win = tk.Toplevel(self)
        win.title("Soutenir Johnson Download")
        win.configure(bg=T.BG)
        win.geometry("420x330")
        win.transient(self)
        win.grab_set()
        pad = tk.Frame(win, bg=T.BG)
        pad.pack(fill="both", expand=True, padx=24, pady=20)
        tk.Label(pad, text="💖 Merci de soutenir le projet !", bg=T.BG,
                 fg=T.INK, font=(T.FONT, 14, "bold")).pack()
        tk.Label(pad, text="Johnson Download est gratuit et le restera.\n"
                           "Votre don finance les mises à jour.", bg=T.BG,
                 fg=T.MUTED, font=(T.FONT, 10), justify="center").pack(
            pady=(6, 14))
        card_f = tk.Frame(pad, bg=T.WHITE, highlightbackground=T.LINE,
                          highlightthickness=1)
        card_f.pack(fill="x")
        tk.Label(card_f, text="📱 Numéro de soutien (MVola)", bg=T.WHITE,
                 fg=T.INK, font=(T.FONT, 10, "bold")).pack(
            anchor="w", padx=14, pady=(10, 0))
        tk.Label(card_f, text="034 37 371 79", bg=T.WHITE, fg=T.GREEN,
                 font=(T.FONT, 17, "bold")).pack(anchor="w", padx=14)

        def copy_num():
            self.clipboard_clear()
            self.clipboard_append("0343737179")
            ok_lbl.config(text="Numéro copié ✔")
        ok_lbl = tk.Label(card_f, text="", bg=T.WHITE, fg=T.GREEN,
                          font=(T.FONT, 9))
        ok_lbl.pack(anchor="w", padx=14)
        tk.Button(card_f, text="Copier le numéro", command=copy_num, bg=T.SKY,
                  fg=T.NAVY, relief="flat", cursor="hand2", padx=10,
                  pady=4).pack(anchor="w", padx=14, pady=(8, 10))
        tk.Button(pad, text="💵 Don par PayPal",
                  command=lambda: webbrowser.open(
                      "https://www.paypal.com/donate/"
                      "?business=jonhsonratsimbaherison@gmail.com"),
                  bg="#00457C", fg=T.WHITE, relief="flat", cursor="hand2",
                  font=(T.FONT, 10, "bold"), pady=8).pack(fill="x",
                                                          pady=(10, 4))
        tk.Button(pad, text="Fermer", command=win.destroy, bg=T.SKY, fg=T.NAVY,
                  relief="flat", cursor="hand2", pady=6).pack(fill="x",
                                                               pady=(4, 0))

    def _check_update_top(self):
        """Vérifie la mise à jour depuis la topbar et propose d'installer."""
        try:
            import johnson_download3 as me
            local = me.APP_VERSION
        except Exception:
            local = "3.0.0"
        try:
            from core.updater import compare_versions, get_latest_version
        except Exception:
            messagebox.showinfo("Johnson Download",
                                f"Version {local} — vérification indisponible.")
            return
        latest = get_latest_version()
        if latest is None:
            messagebox.showinfo("Johnson Download",
                                "Impossible de vérifier (hors ligne ?).")
            return
        if compare_versions(latest, local) > 0:
            if messagebox.askyesno(
                    "Johnson Download",
                    f"Une nouvelle version est disponible : {latest}\n"
                    f"(vous avez {local})\n\n"
                    "Installer la mise à jour maintenant ?\n"
                    "(téléchargement automatique, aucune réinstallation)"):
                self._apply_update_top()
        else:
            messagebox.showinfo("Johnson Download",
                                f"✅ Vous êtes à jour (version {local}).")

    def _apply_update_top(self):
        """Même mécanique éprouvée que la v2.x : télécharge, remplace, relance."""
        try:
            from core.updater import download_update
            import tempfile, subprocess, sys
            tmp_exe = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.exe")
            bat = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.bat")
        except Exception as e:
            messagebox.showerror("Johnson Download", f"Erreur : {e}")
            return
        if not download_update(tmp_exe):
            messagebox.showerror("Johnson Download",
                                 "Échec du téléchargement — réessayez plus tard.")
            return
        me = sys.executable if getattr(sys, "frozen", False) \
            else os.path.abspath(sys.argv[0])
        with open(bat, "w", encoding="utf-8") as f:
            f.write(
                "@echo off\r\n"
                "timeout /t 2 /nobreak >nul\r\n"
                "taskkill /f /im \"Johnson Download 3.exe\" >nul 2>&1\r\n"
                "taskkill /f /im \"Johnson Download.exe\" >nul 2>&1\r\n"
                "timeout /t 1 /nobreak >nul\r\n"
                f"copy /y \"{tmp_exe}\" \"{me}\" >nul\r\n"
                f"start \"\" \"{me}\"\r\n"
                f"del \"%~f0\"\r\n")
        subprocess.Popen(["cmd", "/c", bat],
                         creationflags=subprocess.CREATE_NO_WINDOW)
        self.after(300, self.destroy)

    def _open_account(self):
        """Compte utilisateur : création locale + connexion (données dans
        SQLite local, aucun serveur — vos données restent sur votre PC)."""
        try:
            from storage import accounts
        except ImportError:
            accounts = None
        win = tk.Toplevel(self)
        win.title("Connexion — Johnson Download")
        win.configure(bg=T.BG)
        win.geometry("400x430")
        win.transient(self)
        win.grab_set()
        pad = tk.Frame(win, bg=T.BG)
        pad.pack(fill="both", expand=True, padx=24, pady=20)
        tk.Label(pad, text="👤 Mon compte", bg=T.BG, fg=T.INK,
                 font=(T.FONT, 14, "bold")).pack()
        tk.Label(pad, text="Vos données restent sur votre ordinateur "
                           "(aucun serveur).",
                 bg=T.BG, fg=T.MUTED, font=(T.FONT, 9)).pack(pady=(4, 12))
        tk.Label(pad, text="Nom d'utilisateur :", bg=T.BG, fg=T.INK,
                 font=(T.FONT, 10), anchor="w").pack(fill="x")
        user_e = tk.Entry(pad, font=(T.FONT, 11), bg=T.WHITE, fg=T.INK,
                          relief="flat")
        user_e.pack(fill="x", ipady=7, pady=(4, 10))
        tk.Label(pad, text="Mot de passe :", bg=T.BG, fg=T.INK,
                 font=(T.FONT, 10), anchor="w").pack(fill="x")
        pass_e = tk.Entry(pad, show="•", font=(T.FONT, 11), bg=T.WHITE,
                          fg=T.INK, relief="flat")
        pass_e.pack(fill="x", ipady=7, pady=(4, 12))
        msg = tk.Label(pad, text="", bg=T.BG, fg=T.RED, font=(T.FONT, 9),
                       wraplength=340, justify="left")
        msg.pack(anchor="w")

        def _set_logged(name):
            self.account_btn.config(text=f"👤 {name}", bg="#eaf8f2",
                                    fg=T.GREEN)
            win.destroy()

        def create():
            u, p = user_e.get().strip(), pass_e.get()
            if len(u) < 3 or len(p) < 4:
                msg.config(text="Nom (3+ caractères) et mot de passe (4+).")
                return
            if accounts is None:
                msg.config(text="Module de comptes indisponible.")
                return
            ok, err = accounts.create_account(u, p)
            if ok:
                messagebox.showinfo("Johnson Download", "Compte créé ! ✅")
                _set_logged(u)
            else:
                msg.config(text=err or "Création impossible.")

        def login():
            if accounts is None:
                msg.config(text="Module de comptes indisponible.")
                return
            ok, err = accounts.login(user_e.get().strip(), pass_e.get())
            if ok:
                _set_logged(user_e.get().strip())
            else:
                msg.config(text=err or "Identifiants incorrects.")

        row = tk.Frame(pad, bg=T.BG)
        row.pack(fill="x", pady=(10, 0))
        tk.Button(row, text="Se connecter", command=login, bg=T.BLUE, fg=T.WHITE,
                  relief="flat", cursor="hand2", font=(T.FONT, 10, "bold"),
                  padx=14, pady=7).pack(side="left")
        tk.Button(row, text="Créer un compte", command=create, bg=T.GREEN,
                  fg=T.WHITE, relief="flat", cursor="hand2",
                  font=(T.FONT, 10, "bold"), padx=14, pady=7).pack(
            side="left", padx=(8, 0))
