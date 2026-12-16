# -*- coding: utf-8 -*-
"""
Johnson Download — Téléchargeur universel
Deux onglets simples :
  1. Télécharger : collez un lien (vidéo, MP3, image, document, archive...)
  2. Rechercher  : tapez un mot-clé, choisissez un résultat, téléchargez.
"""

import os
import re
import shutil
import sys
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from urllib.parse import unquote, urlparse

try:
    import requests
except ImportError:
    print("Installez : pip install requests")
    sys.exit(1)

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False

# ---------------------------------------------------------------- Constantes
APP_NAME = "Johnson Download"
APP_VERSION = "2.0.0"

PAYPAL_URL = "https://www.paypal.com/donate/?business=jonhsonratsimbaherison@gmail.com"
SPONSOR_URL = "https://github.com/sponsors/jonhsongabriel"
MVOLA_NUMBER = "034 37 371 79"
MVOLA_NAME = "RATSIMBAHERISON Jonhson"

BG = "#0f1220"
CARD = "#1b1f33"
ACCENT = "#4f7cff"
ACCENT_HOVER = "#3a63d8"
TEXT = "#e8ebff"
MUTED = "#8a90b0"
GREEN = "#2ecc71"
RED = "#ff6b6b"
PINK = "#e84a8a"

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
APP_DIR = (os.path.dirname(os.path.abspath(sys.argv[0]))
           if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
ICON_PNG = os.path.join(BASE_DIR, "assets", "gj-menu-icon.png")
ICON_ICO = os.path.join(BASE_DIR, "assets", "johnson.ico")
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Johnson Download")

SEARCH_COUNT = 15
SEARCH_SOURCES = {"YouTube": "ytsearch", "SoundCloud": "scsearch"}

FMT_AUTO = "Détection automatique"
FMT_BEST = "Vidéo (meilleure qualité)"
FMT_1080 = "Vidéo 1080p"
FMT_720 = "Vidéo 720p"
FMT_MP3 = "MP3 (audio seulement)"
FMT_DIRECT = "Fichier direct (image, zip, texte...)"
FORMATS_LINK = [FMT_AUTO, FMT_BEST, FMT_1080, FMT_720, FMT_MP3, FMT_DIRECT]
FORMATS_SEARCH = [FMT_BEST, FMT_1080, FMT_720, FMT_MP3]

DIRECT_EXT = (
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico",
    ".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma",
    ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv",
    ".pdf", ".txt", ".doc", ".docx", ".xls", ".xlsx", ".pptx",
    ".zip", ".rar", ".7z", ".tar", ".gz", ".iso", ".exe", ".apk",
    ".csv", ".json", ".xml",
)

VIDEO_SITES = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com",
               "facebook.com", "fb.watch", "twitter.com", "x.com", "vimeo.com",
               "dailymotion.com", "twitch.tv", "soundcloud.com")


# ------------------------------------------------------------------ Outils
def find_ffmpeg():
    """Cherche ffmpeg à côté de l'app, dans le bundle PyInstaller ou dans le PATH."""
    candidates = [
        os.path.join(BASE_DIR, "ffmpeg.exe"),
        os.path.join(APP_DIR, "ffmpeg.exe"),
        os.path.join(APP_DIR, "ffmpeg_bin", "ffmpeg.exe"),
        os.path.join(os.path.dirname(APP_DIR), "ffmpeg_bin", "ffmpeg.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return shutil.which("ffmpeg")


def is_direct_url(url):
    """Vrai si le lien pointe directement vers un fichier (image, pdf, zip...)."""
    parsed = urlparse(url)
    ext = os.path.splitext(parsed.path.lower())[1]
    on_video_site = any(s in parsed.netloc.lower() for s in VIDEO_SITES)
    return ext in DIRECT_EXT and not on_video_site


def safe_filename(name):
    """Nettoie un nom de fichier venant d'Internet (anti « ../ » et caractères interdits)."""
    name = unquote(name or "").strip().replace("\\", "/").split("/")[-1]
    name = re.sub(r'[<>:"|?*\x00-\x1f]', "_", name).strip(". ")
    return name[:180] or "fichier_telecharge"


def format_duration(seconds):
    if not seconds:
        return ""
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def normalize_url(text):
    text = text.strip()
    if not text:
        return ""
    if not re.match(r"^(https?|ftp)://", text, re.I):
        text = "https://" + text
    return text


def build_ytdlp_opts(fmt, outdir, ffmpeg_path, hook):
    """Options yt-dlp selon le format choisi."""
    opts = {
        "outtmpl": os.path.join(outdir, "%(title).150s.%(ext)s"),
        "progress_hooks": [hook],
        "noplaylist": True,
        "windowsfilenames": True,
        "quiet": True,
        "no_warnings": True,
    }
    if ffmpeg_path:
        opts["ffmpeg_location"] = ffmpeg_path
    if fmt == FMT_MP3:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3",
                                   "preferredquality": "192"}]
        return opts
    height = {FMT_1080: 1080, FMT_720: 720}.get(fmt)
    if ffmpeg_path:
        if height:
            opts["format"] = (f"bestvideo[height<={height}]+bestaudio/"
                              f"best[height<={height}]/best")
        else:
            opts["format"] = "bestvideo+bestaudio/best"
        opts["merge_output_format"] = "mp4"
    else:  # sans FFmpeg on ne peut pas fusionner image + son : fichier unique
        opts["format"] = f"best[height<={height}]/best" if height else "best"
    return opts


# --------------------------------------------------------------- Application
class JohnsonDownload:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} {APP_VERSION}")
        self.root.geometry("780x700")
        self.root.minsize(700, 620)
        self.root.configure(bg=BG)

        self.logo_img = None
        try:
            self.logo_img = tk.PhotoImage(file=ICON_PNG)
            self.root.iconphoto(True, self.logo_img)
        except tk.TclError:
            pass
        if os.name == "nt":
            try:
                self.root.iconbitmap(ICON_ICO)
            except tk.TclError:
                pass

        self.download_dir = DEFAULT_DIR
        os.makedirs(self.download_dir, exist_ok=True)
        self.cancel_flag = False
        self.busy = False
        self.search_results = []
        self.action_buttons = []

        self._build_styles()
        self._build_ui()
        self.root.bind("<FocusIn>", self._on_focus)

    # ------------------------------------------------------------ Styles / UI
    def _build_styles(self):
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 0, 0, 0),
                    bordercolor=BG, lightcolor=BG, darkcolor=BG)
        s.configure("TNotebook.Tab", background=CARD, foreground=MUTED,
                    padding=(22, 10), font=("Segoe UI", 11, "bold"), borderwidth=0,
                    bordercolor=BG, lightcolor=CARD, darkcolor=CARD)
        s.map("TNotebook.Tab",
              background=[("selected", ACCENT)],
              foreground=[("selected", "white")])
        s.configure("TCombobox", fieldbackground=CARD, background=CARD,
                    foreground=TEXT, arrowcolor=TEXT, padding=6,
                    bordercolor="#2b3050", lightcolor=CARD, darkcolor=CARD)
        s.map("TCombobox", fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", TEXT)])
        self.root.option_add("*TCombobox*Listbox.background", CARD)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT)
        s.configure("Horizontal.TProgressbar", troughcolor=CARD,
                    background=ACCENT, bordercolor=CARD, thickness=12)
        s.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=30, borderwidth=0,
                    font=("Segoe UI", 10), bordercolor=CARD,
                    lightcolor=CARD, darkcolor=CARD)
        s.map("Treeview", background=[("selected", ACCENT)],
              foreground=[("selected", "white")])
        s.configure("Treeview.Heading", background=BG, foreground=MUTED,
                    font=("Segoe UI", 9, "bold"), borderwidth=0, padding=6)
        s.map("Treeview.Heading", background=[("active", BG)])
        s.configure("Vertical.TScrollbar", background="#2b3050", troughcolor=CARD,
                    bordercolor=CARD, lightcolor="#2b3050", darkcolor="#2b3050",
                    arrowcolor=MUTED)

    def _button(self, parent, text, command, bg=CARD, fg=TEXT, hover=None,
                font=("Segoe UI", 10, "bold"), padx=14, pady=8, action=False):
        hover = hover or ACCENT_HOVER
        b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                      activebackground=hover, activeforeground="white",
                      disabledforeground="#5a607f", relief="flat", bd=0,
                      highlightthickness=0,
                      cursor="hand2", font=font, padx=padx, pady=pady)
        b.bind("<Enter>", lambda e: b["state"] == "normal" and b.config(bg=hover))
        b.bind("<Leave>", lambda e: b["state"] == "normal" and b.config(bg=bg))
        if action:
            self.action_buttons.append(b)
        return b

    def _entry(self, parent, font=("Segoe UI", 12)):
        return tk.Entry(parent, font=font, bg=CARD, fg=TEXT, insertbackground=TEXT,
                        relief="flat", highlightthickness=1,
                        highlightbackground="#2b3050", highlightcolor=ACCENT)

    def _label(self, parent, text, size=10, bold=False, color=TEXT, **kw):
        return tk.Label(parent, text=text, bg=BG, fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"), **kw)

    def _build_ui(self):
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True, padx=18, pady=14)

        # --- En-tête
        header = tk.Frame(outer, bg=BG)
        header.pack(fill="x", pady=(0, 10))
        if self.logo_img is not None:
            tk.Label(header, image=self.logo_img, bg=BG).pack(side="left", padx=(0, 12))
        titles = tk.Frame(header, bg=BG)
        titles.pack(side="left")
        title_row = tk.Frame(titles, bg=BG)
        title_row.pack(anchor="w")
        self._label(title_row, "Johnson Download", 20, True, ACCENT).pack(side="left")
        ver = tk.Label(title_row, text=f" v{APP_VERSION} ", bg="#243b66", fg="#9db8ff",
                       font=("Segoe UI", 8, "bold"))
        ver.pack(side="left", padx=(8, 0), pady=(6, 0))
        self._label(titles, "⚡ Téléchargez tout : vidéos, MP3, images, documents…",
                    10, color=TEXT).pack(anchor="w")
        self._label(titles, "Gratuit • Sans publicité • FFmpeg inclus",
                    9, color=MUTED).pack(anchor="w")
        self._button(header, "💖 Soutenir le projet", self.show_support, bg=PINK,
                     fg="white", hover="#c93a74", padx=14, pady=8).pack(side="right")

        # --- Pied de page (créé avant les onglets pour garder sa place)
        footer = tk.Frame(outer, bg=BG)
        footer.pack(side="bottom", fill="x", pady=(10, 0))

        dest = tk.Frame(footer, bg=BG)
        dest.pack(fill="x")
        self.dir_label = self._label(dest, "", 9, color=MUTED, anchor="w", justify="left")
        self.dir_label.pack(side="left", fill="x", expand=True)
        self._button(dest, "Ouvrir", self.open_dir, padx=10, pady=3,
                     font=("Segoe UI", 9)).pack(side="right", padx=(6, 0))
        self._button(dest, "📂 Changer", self.choose_dir, padx=10, pady=3,
                     font=("Segoe UI", 9)).pack(side="right")
        self._refresh_dir_label()

        self.progress = ttk.Progressbar(footer, mode="determinate", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True, pady=(8, 4))
        self.progress_label = self._label(footer, "", 10, True, ACCENT)
        self.progress_label.pack(side="right", padx=(10, 0), pady=(8, 4))

        status_row = tk.Frame(footer, bg=BG)
        status_row.pack(fill="x")
        self.cancel_btn = self._button(status_row, "✋ Annuler", self.cancel_download,
                                       padx=10, pady=3, font=("Segoe UI", 9))
        self.cancel_btn.pack(side="right")
        self.cancel_btn.config(state="disabled")
        self.status_label = self._label(status_row, "Prêt.", 10, color=MUTED,
                                        anchor="w", justify="left", wraplength=560)
        self.status_label.pack(side="left", fill="x", expand=True)

        self.log_text = tk.Text(footer, height=4, bg=CARD, fg="#c8ccf0", relief="flat",
                                font=("Consolas", 9), state="disabled", bd=0,
                                highlightthickness=0, padx=8, pady=6)
        self.log_text.pack(fill="x", pady=(6, 0))

        # --- Onglets
        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)
        tab_dl = tk.Frame(self.notebook, bg=BG)
        tab_search = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab_dl, text="⬇️  Télécharger un lien")
        self.notebook.add(tab_search, text="🔍  Rechercher")
        self._build_download_tab(tab_dl)
        self._build_search_tab(tab_search)

    # ---- Onglet 1 : coller un lien
    def _build_download_tab(self, tab):
        pad = tk.Frame(tab, bg=BG)
        pad.pack(fill="both", expand=True, padx=4, pady=14)

        # Carte centrale
        card = tk.Frame(pad, bg=CARD)
        card.pack(fill="x")
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=18, pady=16)

        self._label(inner, "1.  Collez le lien", 11, True).pack(anchor="w")
        row = tk.Frame(inner, bg=CARD)
        row.pack(fill="x", pady=(6, 14))
        self.url_entry = self._entry(row)
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=9)
        self.url_entry.bind("<Return>", lambda e: self.start_link_download())
        self._button(row, "📋 Coller", self.paste_clipboard).pack(side="left", padx=(8, 0))

        self._label(inner, "2.  Choisissez le format", 11, True).pack(anchor="w")
        self.format_var = tk.StringVar(value=FMT_AUTO)
        ttk.Combobox(inner, textvariable=self.format_var, values=FORMATS_LINK,
                     state="readonly", font=("Segoe UI", 11)).pack(fill="x", pady=(6, 14))

        self.dl_btn = self._button(inner, "⬇️   TÉLÉCHARGER MAINTENANT",
                                   self.start_link_download,
                                   bg=ACCENT, fg="white", font=("Segoe UI", 13, "bold"),
                                   pady=13, action=True)
        self.dl_btn.pack(fill="x")

        # Raccourcis de sites populaires
        self._label(pad, "Sites populaires — copiez le lien, ou cherchez dans l'onglet Rechercher :",
                    9, color=MUTED).pack(anchor="w", pady=(16, 4))
        sites = tk.Frame(pad, bg=BG)
        sites.pack(fill="x")
        for name, url in [("▶️ YouTube", "https://www.youtube.com"),
                          ("🎵 TikTok", "https://www.tiktok.com"),
                          ("📘 Facebook", "https://www.facebook.com"),
                          ("📷 Instagram", "https://www.instagram.com"),
                          ("🐦 X", "https://x.com")]:
            self._button(sites, name,
                         lambda u=url: (self.url_entry.delete(0, "end"),
                                        self.url_entry.insert(0, u)),
                         padx=10, pady=6, font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))

        self._label(pad, "Fonctionne avec YouTube, TikTok, Facebook, Instagram, X…\n"
                         "et avec les liens directs (image, PDF, ZIP, APK…).",
                    9, color=MUTED, justify="left").pack(anchor="w", pady=(10, 0))

    # ---- Onglet 2 : recherche réelle
    def _build_search_tab(self, tab):
        pad = tk.Frame(tab, bg=BG)
        pad.pack(fill="both", expand=True, padx=4, pady=18)

        row = tk.Frame(pad, bg=BG)
        row.pack(fill="x")
        self.search_entry = self._entry(row)
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=9)
        self.search_entry.bind("<Return>", lambda e: self.start_search())
        self.source_var = tk.StringVar(value="YouTube")
        ttk.Combobox(row, textvariable=self.source_var, values=list(SEARCH_SOURCES),
                     state="readonly", width=11, font=("Segoe UI", 10)).pack(side="left", padx=(8, 0))
        self.search_btn = self._button(row, "🔍 Rechercher", self.start_search,
                                       bg=ACCENT, fg="white", action=True)
        self.search_btn.pack(side="left", padx=(8, 0))

        self.results_info = self._label(pad, "Tapez un mot-clé (ex. : nom d'une chanson, d'un clip, d'un tuto).",
                                        9, color=MUTED)
        self.results_info.pack(anchor="w", pady=(8, 4))

        bottom = tk.Frame(pad, bg=BG)
        bottom.pack(side="bottom", fill="x", pady=(10, 0))
        self.search_format_var = tk.StringVar(value=FMT_BEST)
        ttk.Combobox(bottom, textvariable=self.search_format_var, values=FORMATS_SEARCH,
                     state="readonly", width=24, font=("Segoe UI", 10)).pack(side="left")
        self.sel_btn = self._button(bottom, "⬇️  Télécharger la sélection",
                                    self.download_selected, bg=GREEN, fg="white",
                                    hover="#27ae60", action=True)
        self.sel_btn.pack(side="right")

        table = tk.Frame(pad, bg=CARD)
        table.pack(fill="both", expand=True)
        self.thumb_refs = {}  # iid -> PhotoImage (évite le ramasse-miettes)
        self.tree = ttk.Treeview(table, columns=("thumb", "title", "channel", "duration"),
                                 show="headings", selectmode="browse", height=6)
        self.tree.heading("thumb", text="")
        self.tree.heading("title", text="Titre")
        self.tree.heading("channel", text="Chaîne / Artiste")
        self.tree.heading("duration", text="Durée")
        self.tree.column("thumb", width=90, anchor="center", stretch=False)
        self.tree.column("title", width=330, anchor="w")
        self.tree.column("channel", width=150, anchor="w")
        self.tree.column("duration", width=70, anchor="center", stretch=False)
        sb = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", lambda e: self.download_selected())


    # ---------------------------------------------------------------- Support
    def show_support(self):
        win = tk.Toplevel(self.root)
        win.title("Soutenir Johnson Download")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self.root)
        box = tk.Frame(win, bg=BG)
        box.pack(padx=28, pady=22)
        self._label(box, "💖 Merci de soutenir le projet !", 15, True).pack()
        self._label(box, "Johnson Download est gratuit et le restera.\n"
                         "Votre don finance les mises à jour et les corrections.",
                    10, color=MUTED, justify="center").pack(pady=(6, 16))

        card = tk.Frame(box, bg=CARD)
        card.pack(fill="x", pady=4)
        tk.Label(card, text="🟡  MVola (Madagascar)", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
        tk.Label(card, text=MVOLA_NUMBER, bg=CARD, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=14)
        tk.Label(card, text=MVOLA_NAME, bg=CARD, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=14)
        copied = tk.Label(card, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 9))

        def copy_number():
            self.root.clipboard_clear()
            self.root.clipboard_append(MVOLA_NUMBER.replace(" ", ""))
            copied.config(text="Numéro copié ✔")
        self._button(card, "Copier le numéro", copy_number, padx=10, pady=4,
                     font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(8, 2))
        copied.pack(anchor="w", padx=14, pady=(0, 10))

        self._button(box, "💵  Don par PayPal", lambda: webbrowser.open(PAYPAL_URL),
                     bg="#00457C", hover="#003864", fg="white").pack(fill="x", pady=(10, 4))
        self._button(box, "❤️  GitHub Sponsors", lambda: webbrowser.open(SPONSOR_URL),
                     bg="#EA4AAA", hover="#c93a8f", fg="white").pack(fill="x", pady=4)
        self._button(box, "Fermer", win.destroy, padx=10).pack(pady=(12, 0))

    # ---------------------------------------------------------------- Helpers
    def _refresh_dir_label(self):
        self.dir_label.config(text=f"📁 {self.download_dir}")

    def log(self, msg):
        def _do():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", msg + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.root.after(0, _do)

    def set_status(self, msg, color=MUTED):
        self.root.after(0, lambda: self.status_label.config(text=msg, fg=color))

    def set_progress(self, pct):
        def _do():
            self.progress.configure(value=pct)
            self.progress_label.config(text=f"{pct:.0f} %" if pct else "")
        self.root.after(0, _do)

    def set_busy(self, busy):
        self.busy = busy
        state = "disabled" if busy else "normal"
        for b in self.action_buttons:
            b.config(state=state)
        self.cancel_btn.config(state="normal" if busy else "disabled")

    def _on_focus(self, event):
        """Pré-remplit le lien si le presse-papiers contient une adresse web."""
        if event.widget is not self.root or self.busy:
            return
        if self.url_entry.get().strip():
            return
        try:
            clip = self.root.clipboard_get().strip()
        except tk.TclError:
            return
        if re.match(r"^https?://\S+$", clip):
            self.url_entry.insert(0, clip)

    def paste_clipboard(self):
        try:
            text = self.root.clipboard_get().strip()
        except tk.TclError:
            self.log("Presse-papiers vide.")
            return
        self.url_entry.delete(0, "end")
        self.url_entry.insert(0, text)
        self.log("Lien collé : " + text)

    def choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.download_dir)
        if d:
            self.download_dir = d
            self._refresh_dir_label()

    def open_dir(self):
        try:
            if os.name == "nt":
                os.startfile(self.download_dir)  # type: ignore[attr-defined]
            else:
                webbrowser.open("file://" + self.download_dir)
        except Exception as e:
            self.log(f"Impossible d'ouvrir le dossier : {e}")

    def cancel_download(self):
        self.cancel_flag = True
        self.set_status("Annulation demandée...", MUTED)

    def _finish(self, ok, msg):
        """ok = True (réussi), False (erreur), None (annulé)."""
        def _do():
            self.set_busy(False)
            if ok:
                self.set_status(msg, GREEN)
            elif ok is None:
                self.set_status(msg, MUTED)
            else:
                self.set_status(msg, RED)
                messagebox.showerror(APP_NAME, msg)
            self.log(msg)
        self.root.after(0, _do)

    # ------------------------------------------------------------- Recherche
    def start_search(self):
        if self.busy:
            return
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning(APP_NAME, "Tapez d'abord un mot-clé à rechercher.")
            return
        if not HAS_YTDLP:
            messagebox.showerror(APP_NAME, "yt-dlp manquant. Lancez : pip install yt-dlp")
            return
        self.set_busy(True)
        self.cancel_btn.config(state="disabled")
        self.progress.configure(value=0)
        self.set_status(f"Recherche de « {query} »...", MUTED)
        threading.Thread(target=self._search, args=(query, self.source_var.get()),
                         daemon=True).start()

    def _search(self, query, source):
        prefix = SEARCH_SOURCES.get(source, "ytsearch")
        try:
            opts = {"quiet": True, "no_warnings": True,
                    "extract_flat": True, "skip_download": True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(f"{prefix}{SEARCH_COUNT}:{query}", download=False)
            results = []
            for e in (info or {}).get("entries") or []:
                if not e:
                    continue
                url = e.get("webpage_url") or e.get("url") or ""
                if not url.startswith("http") and e.get("id") and prefix == "ytsearch":
                    url = "https://www.youtube.com/watch?v=" + e["id"]
                if not url.startswith("http"):
                    continue
                results.append({
                    "title": e.get("title") or "(sans titre)",
                    "channel": e.get("channel") or e.get("uploader") or "",
                    "duration": format_duration(e.get("duration")),
                    "url": url,
                    "thumb": (e.get("thumbnail") or
                              (f"https://i.ytimg.com/vi/{e['id']}/mqdefault.jpg"
                               if e.get("id") and prefix == "ytsearch" else "")),
                })
            self.root.after(0, lambda: self._show_results(query, results))
        except Exception as e:
            self.root.after(0, lambda: self._search_failed(str(e)))

    def _show_results(self, query, results):
        self.search_results = results
        self.thumb_refs.clear()
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(results):
            iid = str(i)
            self.tree.insert("", "end", iid=iid,
                             values=("", r["title"], r["channel"], r["duration"]))
            thumb = r.get("thumb")
            if thumb:
                threading.Thread(target=self._load_thumb, args=(iid, thumb),
                                 daemon=True).start()
        self.set_busy(False)
        if results:
            self.tree.selection_set("0")
            self.results_info.config(
                text=f"{len(results)} résultats pour « {query} » — double-clic ou bouton vert pour télécharger.")
            self.set_status("Recherche terminée.", GREEN)
        else:
            self.results_info.config(text=f"Aucun résultat pour « {query} ».")
            self.set_status("Aucun résultat.", MUTED)

    def _search_failed(self, err):
        self.set_busy(False)
        self.set_status("La recherche a échoué (vérifiez votre connexion).", RED)
        self.log(f"Erreur de recherche : {err}")

    def download_selected(self):
        if self.busy:
            return
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Sélectionnez d'abord un résultat dans la liste.")
            return
        item = self.search_results[int(sel[0])]
        self._start(item["url"], self.search_format_var.get())

    def _load_thumb(self, iid, url):
        """Charge une vignette en arrière-plan puis l'affiche dans la liste."""
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            data = requests.get(url, headers=headers, timeout=10).content
            from PIL import Image, ImageTk
            import io
            img = Image.open(io.BytesIO(data)).convert("RGB")
            img.thumbnail((80, 45), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
        except Exception:
            return

        def _do():
            if not self.tree.exists(iid):
                return
            self.thumb_refs[iid] = photo
            row = self.tree.item(iid, "values")
            self.tree.item(iid, values=("🖼", row[1], row[2], row[3]))
            self.tree.column("thumb", width=90)
        self.root.after(0, _do)

    # ----------------------------------------------------------- Téléchargement
    def start_link_download(self):
        if self.busy:
            return
        url = normalize_url(self.url_entry.get())
        if not url:
            messagebox.showwarning(APP_NAME, "Collez d'abord un lien.")
            return
        self._start(url, self.format_var.get())

    def _start(self, url, fmt):
        self.cancel_flag = False
        self.set_busy(True)
        self.progress.configure(value=0)
        self.set_status("Démarrage...", MUTED)
        threading.Thread(target=self._download, args=(url, fmt), daemon=True).start()

    def _download(self, url, fmt):
        try:
            if fmt == FMT_DIRECT or (fmt == FMT_AUTO and is_direct_url(url)):
                ok, msg = self._download_direct(url)
            else:
                ok, msg = self._download_ytdlp(url, fmt)
                if ok is False and fmt == FMT_AUTO and not self.cancel_flag:
                    self.log("Aucune vidéo détectée, essai en téléchargement direct...")
                    ok, msg = self._download_direct(url)
            self._finish(ok, msg)
        except Exception as e:
            if self.cancel_flag:
                self._finish(None, "Téléchargement annulé.")
            else:
                self._finish(False, f"Erreur : {e}")

    def _hook(self, d):
        if self.cancel_flag:
            raise yt_dlp.utils.DownloadCancelled()
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes", 0)
            speed = (d.get("_speed_str") or "").strip()
            if total:
                self.set_progress(done / total * 100)
                self.set_status(f"Téléchargement... {done/1e6:.1f} / {total/1e6:.1f} Mo  {speed}")
            else:
                self.set_status(f"Téléchargement... {done/1e6:.1f} Mo  {speed}")
        elif d["status"] == "finished":
            self.set_progress(100)
            self.set_status("Finalisation...")

    def _download_ytdlp(self, url, fmt):
        if not HAS_YTDLP:
            return False, "yt-dlp manquant. Lancez : pip install yt-dlp"
        ffmpeg_path = find_ffmpeg()
        if fmt == FMT_MP3 and not ffmpeg_path:
            return False, ("FFmpeg est introuvable : la conversion MP3 est impossible. "
                           "Utilisez la version .exe (FFmpeg inclus) ou installez FFmpeg.")
        if not ffmpeg_path:
            self.log("FFmpeg introuvable : téléchargement en fichier unique (qualité limitée).")
        self.log(f"Analyse du lien : {url}")
        opts = build_ytdlp_opts(fmt, self.download_dir, ffmpeg_path, self._hook)
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except yt_dlp.utils.DownloadCancelled:
            return None, "Téléchargement annulé."
        except Exception as e:
            if self.cancel_flag:
                return None, "Téléchargement annulé."
            return False, f"Téléchargement impossible : {e}"
        title = (info or {}).get("title", "fichier")
        return True, f"✅ Téléchargé : {title}"

    def _download_direct(self, url):
        self.log(f"Téléchargement direct : {url}")
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        path = None
        try:
            with requests.get(url, headers=headers, stream=True, timeout=30) as r:
                r.raise_for_status()
                filename = os.path.basename(urlparse(url).path)
                cd = r.headers.get("Content-Disposition", "")
                m = (re.search(r"filename\*=(?:UTF-8'')?([^;]+)", cd, re.I)
                     or re.search(r'filename="?([^";]+)"?', cd, re.I))
                if m:
                    filename = m.group(1)
                filename = safe_filename(filename)
                if "." not in filename:
                    ctype = r.headers.get("Content-Type", "").split(";")[0].strip()
                    if ctype == "text/html":
                        filename += ".html"
                total = int(r.headers.get("Content-Length", 0))
                path = os.path.join(self.download_dir, filename)
                base, ext = os.path.splitext(path)
                i = 1
                while os.path.exists(path):
                    path = f"{base}({i}){ext}"
                    i += 1
                done = 0
                with open(path, "wb") as fh:
                    for chunk in r.iter_content(chunk_size=65536):
                        if self.cancel_flag:
                            raise InterruptedError
                        fh.write(chunk)
                        done += len(chunk)
                        if total:
                            self.set_progress(done / total * 100)
                            self.set_status(f"Téléchargement... {done/1e6:.1f} / {total/1e6:.1f} Mo")
                        else:
                            self.set_status(f"Téléchargement... {done/1e6:.1f} Mo")
        except InterruptedError:
            if path and os.path.exists(path):
                os.remove(path)
            return None, "Téléchargement annulé."
        except Exception as e:
            if path and os.path.exists(path):
                os.remove(path)
            return False, f"Téléchargement impossible : {e}"
        self.set_progress(100)
        return True, f"✅ Fichier enregistré : {os.path.basename(path)}"


def main():
    if os.name == "nt":  # texte net sur écrans haute résolution
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    JohnsonDownload(root)
    root.mainloop()


if __name__ == "__main__":
    main()
