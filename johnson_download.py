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
import subprocess
import sys
import tempfile
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from urllib.parse import unquote, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from core.security import SecurityError, sha256_file, validate_url
    from core.inspector import human_size, inspect_url
    from storage import db as store
    from automation import rules as auto
    from core.updater import (compare_versions, download_update,
                              get_latest_version, release_url)
    HAS_MODULES = True
except ImportError:
    HAS_MODULES = False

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

try:
    import licensing  # licence Pro hors ligne (voir licensing.py)
except ImportError:
    licensing = None

# ---------------------------------------------------------------- Constantes
APP_NAME = "Johnson Download"
APP_VERSION = "3.0.0"  # v3.0 : plateforme (catalogue logiciels + interface 9 pages)
# La version 2.x reste disponible : Paramètres v3 → « Ouvrir l'interface classique ».

PAYPAL_URL = "https://www.paypal.com/donate/?business=jonhsonratsimbaherison@gmail.com"
SPONSOR_URL = "https://github.com/sponsors/jonhsongabriel"
SUPPORT_NUMBER = "0343737179"

BG = "#0f1220"
CARD = "#1b1f33"
ACCENT = "#4f7cff"
ACCENT_HOVER = "#3a63d8"
TEXT = "#e8ebff"
MUTED = "#8a90b0"
GREEN = "#2ecc71"
RED = "#ff6b6b"
PINK = "#e84a8a"
BORDER = "#2b3050"
LOG_FG = "#c8ccf0"
BADGE_BG = "#243b66"
BADGE_FG = "#9db8ff"

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
APP_DIR = (os.path.dirname(os.path.abspath(sys.argv[0]))
           if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
ICON_PNG = os.path.join(BASE_DIR, "assets", "gj-menu-icon.png")
ICON_ICO = os.path.join(BASE_DIR, "assets", "johnson.ico")
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Johnson Download")

FREE_QUEUE_LIMIT = 3   # éléments max dans la file en version gratuite
PRO_PARALLEL = 3       # téléchargements simultanés en version Pro
PRO_MAX_SPEED = "0"    # illimitée ; gratuit : "5M" (5 Mo/s) — argument de vente Pro
BUY_URL = ""           # lien de votre page de vente (Gumroad, Lemon Squeezy...)

SEARCH_COUNT = 30  # résultats par page (approfondi : 30 au lieu de 20)
# Sources de recherche — seules celles SUPPORTÉES par yt-dlp (testées réellement)
# (dmsearch/vmsearch/tiktoksearch n'existent pas : "Unsupported url scheme")
SEARCH_SOURCES = {
    "Tout (toutes plateformes)": "all",
    "YouTube": "ytsearch",
    "SoundCloud (musique)": "scsearch",
}
SEARCH_ALL_SOURCES = ["ytsearch30", "scsearch30"]  # 60 résultats pour « Tout »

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


# Dossiers de classement automatique
CATEGORY_FOLDERS = {
    "Videos": (".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".ts"),
    "Musique": (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma", ".opus"),
    "Images": (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico"),
    "Documents": (".pdf", ".txt", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"),
    "Logiciels": (".exe", ".msi", ".apk"),
    "Archives": (".zip", ".rar", ".7z", ".tar", ".gz", ".iso"),
}

def category_for(filename):
    """Renvoie le sous-dossier de classement pour un fichier ('' si inconnu)."""
    ext = os.path.splitext(filename.lower())[1]
    for folder, exts in CATEGORY_FOLDERS.items():
        if ext in exts:
            return folder
    return ""


def notify_windows(title, message):
    """Notification toast Windows 10/11, silencieuse si indisponible."""
    try:
        from ctypes import windll
        windll.wscript  # noqa
    except Exception:
        pass
    try:
        import subprocess
        ps = ("[Windows.UI.Notifications.ToastNotificationManager, "
              "Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null; "
              "$t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent(" 
              "[Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
              "$t.GetElementsByTagName('text').Item(0).InnerText = '{t}'; "
              "$t.GetElementsByTagName('text').Item(1).InnerText = '{m}'; "
              "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Johnson Download').Show(" 
              "[Windows.UI.Notifications.ToastNotification]::new($t))"
              ).format(t=title.replace("'", ""), m=message.replace("'", ""))
        subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                       creationflags=0x08000000, timeout=10)
    except Exception:
        pass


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


def is_playlist_url(url):
    """Vrai pour une page de playlist/album (pas pour une vidéo ouverte dans une playlist)."""
    u = (url or "").lower()
    return ("/playlist?" in u or "/sets/" in u or "/album/" in u
            or ("list=" in u and "watch?v=" not in u and "youtu.be/" not in u))


def build_ytdlp_opts(fmt, outdir, ffmpeg_path, hook, pro=False, url=""):
    """Options yt-dlp selon le format choisi (playlists, 4K, vitesse : réservés au Pro)."""
    opts = {
        "outtmpl": os.path.join(outdir, "%(title).150s.%(ext)s"),
        "progress_hooks": [hook],
        "concurrent_fragment_downloads": 4,  # multi-connexions accélérées
        "retries": 10,                        # reprise auto après coupure
        "fragment_retries": 10,
        "continuedl": True,                   # reprend un téléchargement partiel
        "noplaylist": True,
        "windowsfilenames": True,
        "quiet": True,
        "no_warnings": True,
    }
    if not pro:
        opts["max_height"] = 1080   # gratuit plafonné au 1080p
        opts["ratelimit"] = 5 * 1024 * 1024  # gratuit limité à 5 Mo/s
    if is_playlist_url(url):
        if pro:  # Pro : toute la playlist, rangée dans son propre dossier
            opts["noplaylist"] = False
            opts["outtmpl"] = os.path.join(
                outdir, "%(playlist_title&{}/|)s%(title).150s.%(ext)s")
        else:    # Gratuit : seulement le premier élément
            opts["playlistend"] = 1
    if ffmpeg_path:
        opts["ffmpeg_location"] = ffmpeg_path
    if fmt == FMT_MP3:
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3",
                                   "preferredquality": "192" if not pro else "0"}]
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
        self.root.geometry("980x760")
        self.root.minsize(740, 560)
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
        self.queue = []          # file d'attente [{url, fmt, title}]
        self.active_downloads = []  # téléchargements en cours (Pro : parallèle)
        self.queue_running = False
        self.history = []        # [{title, url, fmt}]
        if HAS_MODULES:
            # Download Memory (CDC §5.4) : historique persistant SQLite
            try:
                self.history = [{"title": h["title"], "url": h["url"],
                                 "fmt": h["fmt"]} for h in store.get_history()]
            except Exception:
                pass
        self._load_theme()
        self.search_results = []
        self.action_buttons = []
        self._pil_cache = {}      # url -> image PIL (évite de retélécharger)
        self._cols = 0            # nb de colonnes actuel de la grille
        self._relayout_job = None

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
                    bordercolor=BORDER, lightcolor=CARD, darkcolor=CARD)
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
        s.configure("Vertical.TScrollbar", background=BORDER, troughcolor=CARD,
                    bordercolor=CARD, lightcolor=BORDER, darkcolor=BORDER,
                    arrowcolor=MUTED)

    def _button(self, parent, text, command, bg=None, fg=None, hover=None,
                font=("Segoe UI", 10, "bold"), padx=14, pady=8, action=False):
        # Valeurs lues À L'APPEL (suit le thème) — pas à la définition
        bg = bg or CARD
        fg = fg or TEXT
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
                        highlightbackground=BORDER, highlightcolor=ACCENT)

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
        ver = tk.Label(title_row, text=f" v{APP_VERSION} ", bg=BADGE_BG, fg=BADGE_FG,
                       font=("Segoe UI", 8, "bold"))
        ver.pack(side="left", padx=(8, 0), pady=(6, 0))
        self.license_btn = self._button(title_row, "", self.show_license, padx=8, pady=2,
                                        font=("Segoe UI", 8, "bold"))
        self.license_btn.pack(side="left", padx=(8, 0), pady=(6, 0))
        self._refresh_license_btn()
        self._label(titles, "⚡ Téléchargez tout : vidéos, MP3, images, documents…",
                    10, color=TEXT).pack(anchor="w")
        self._label(titles, "Gratuit • Sans publicité • FFmpeg inclus",
                    9, color=MUTED).pack(anchor="w")
        self._button(header, "💖 Soutenir le projet", self.show_support, bg=PINK,
                     fg="white", hover="#c93a74", padx=14, pady=8).pack(side="right")
        self.update_btn = self._button(header, "🔄 Mise à jour", self.check_update,
                                       padx=12, pady=8, font=("Segoe UI", 10, "bold"))
        self.update_btn.pack(side="right", padx=(0, 8))
        self._build_rest(outer)

    # ------------------------------------------------------- Mise à jour (CDC 13)
    def _refresh_license_btn(self):
        self.license_btn.config(text="⭐ Pro" if self.pro_active() else "🔑 Activer Pro")

    def show_license(self):
        win = tk.Toplevel(self.root)
        win.title("Licence Pro")
        win.configure(bg=BG)
        win.geometry("540x330")
        win.transient(self.root)
        win.grab_set()
        pad = tk.Frame(win, bg=BG)
        pad.pack(fill="both", expand=True, padx=20, pady=16)
        info = licensing.license_info() if licensing else None
        if info:
            self._label(pad, "⭐ Johnson Download Pro est activé", 13, True, GREEN
                        ).pack(anchor="w")
            self._label(pad, f"Licence : {info.get('e', '')}  (émise le {info.get('i', '')})",
                        10, color=MUTED).pack(anchor="w", pady=(6, 0))
            self._button(pad, "Fermer", win.destroy, padx=14, pady=6).pack(anchor="w", pady=16)
            return
        self._label(pad, "Passez à Pro — paiement unique", 13, True, ACCENT).pack(anchor="w")
        self._label(pad, f"• File d'attente illimitée (gratuit : {FREE_QUEUE_LIMIT})\n"
                         "• Playlists et albums complets (gratuit : 1er élément)\n"
                         "• Vitesse illimitée + 3 téléchargements en parallèle "
                         "(gratuit : 5 Mo/s, 1 à la fois)\n"
                         "• Qualité jusqu'à la 4K et MP3 320 kbps "
                         "(gratuit : 1080p / 192 kbps)\n"
                         "• Soutien au développement du logiciel",
                    10, justify="left").pack(anchor="w", pady=(8, 10))
        self._label(pad, "Collez votre clé de licence :", 10, color=MUTED).pack(anchor="w")
        entry = self._entry(pad, font=("Consolas", 10))
        entry.pack(fill="x", ipady=6, pady=(4, 8))
        msg = self._label(pad, "", 9, color=RED, anchor="w", justify="left", wraplength=480)
        msg.pack(anchor="w")

        def activate():
            if licensing is None or not getattr(licensing, "HAS_CRYPTO", False):
                msg.config(text="Module de licence indisponible (pip install cryptography).")
                return
            if licensing.save_license(entry.get()):
                self._refresh_license_btn()
                messagebox.showinfo(APP_NAME, "Merci ! Johnson Download Pro est activé. ⭐")
                win.destroy()
            else:
                msg.config(text="Clé invalide. Vérifiez qu'elle est copiée en entier.")

        row = tk.Frame(pad, bg=BG)
        row.pack(anchor="w", pady=10)
        self._button(row, "✅ Activer", activate, bg=GREEN, fg="white", hover="#27ae60",
                     padx=14, pady=7, font=("Segoe UI", 10, "bold")).pack(side="left")
        if BUY_URL:
            self._button(row, "🛒 Acheter Pro", self.open_buy_page,
                         bg=ACCENT, fg="white", padx=14, pady=7,
                         font=("Segoe UI", 10, "bold")).pack(side="left", padx=(8, 0))
        self._button(row, "Fermer", win.destroy, padx=14, pady=7).pack(side="left", padx=(8, 0))

    def open_buy_page(self):
        """Ouvre la page de vente Pro (locale si elle existe, sinon BUY_URL)."""
        if BUY_URL:
            webbrowser.open(BUY_URL)
            return
        candidates = [os.path.join(BASE_DIR, "docs", "page-pro.html"),
                      os.path.join(APP_DIR, "docs", "page-pro.html")]
        local = next((c for c in candidates if os.path.exists(c)), None)
        if local:
            webbrowser.open("file:///" + os.path.abspath(local).replace("\\", "/"))
        else:
            messagebox.showinfo(
                APP_NAME,
                "Pour acheter Johnson Download Pro :\n\n"
                f"MVola / Orange Money : {SUPPORT_NUMBER}\n"
                f"PayPal : {PAYPAL_URL}\n\n"
                "Vous recevrez votre clé JD1-... après le paiement.")

    def check_update(self):
        """Compare la version locale à la dernière release GitHub."""
        if not HAS_MODULES:
            webbrowser.open(release_url())
            return
        self.update_btn.config(state="disabled", text="🔄 Vérification…")
        self.set_status("Recherche de mise à jour...", MUTED)

        def worker():
            latest = get_latest_version()
            def _show():
                self.update_btn.config(state="normal", text="🔄 Mise à jour")
                if latest is None:
                    self.set_status("Impossible de vérifier (hors ligne ?).", MUTED)
                    return
                cmp = compare_versions(latest, APP_VERSION)
                if cmp > 0:
                    if messagebox.askyesno(
                            APP_NAME,
                            f"Une nouvelle version est disponible : {latest}\n"
                            f"(vous avez {APP_VERSION})\n\n"
                            "Installer la mise à jour maintenant ?\n"
                            "(téléchargement automatique, aucune réinstallation)"):
                        self._apply_update()
                    self.set_status(f"⬆ Version {latest} disponible !", GREEN)
                else:
                    self.set_status(f"✅ Vous êtes à jour (v{APP_VERSION}).", GREEN)
            self.root.after(0, _show)
        threading.Thread(target=worker, daemon=True).start()

    def _apply_update(self):
        """Mise à jour intégrée : télécharge le nouvel exe et le remplace au
        redémarrage (script .cmd). Aucune réinstallation nécessaire."""
        self.update_btn.config(state="disabled", text="⬇ Téléchargement…")
        self.set_status("Téléchargement de la mise à jour…", MUTED)
        tmp_exe = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.exe")
        bat = os.path.join(tempfile.gettempdir(), "JohnsonUpdate.bat")

        def progress(pct):
            self.root.after(0, lambda: self.set_status(
                f"Téléchargement de la mise à jour… {pct:.0f}%", MUTED))

        def worker():
            try:
                ok = download_update(tmp_exe, progress)
            except Exception:
                ok = False

            def _done():
                self.update_btn.config(state="normal", text="🔄 Mise à jour")
                if not ok:
                    self.set_status("Échec de la mise à jour (réessayez plus tard).", RED)
                    return
                # Script : attend la fermeture de l'app, remplace l'exe, relance.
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
                self.root.after(300, self.root.destroy)  # quitte, le script prend le relais
            self.root.after(0, _done)
        threading.Thread(target=worker, daemon=True).start()

    def _build_rest(self, outer):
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

        prog_row = tk.Frame(footer, bg=BG)
        prog_row.pack(fill="x", pady=(8, 4))
        self.progress = ttk.Progressbar(prog_row, mode="determinate", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True)
        self.progress_label = self._label(prog_row, "", 10, True, ACCENT)
        self.progress_label.pack(side="right", padx=(10, 0))

        status_row = tk.Frame(footer, bg=BG)
        status_row.pack(fill="x")
        self.cancel_btn = self._button(status_row, "✋ Annuler", self.cancel_download,
                                       padx=10, pady=3, font=("Segoe UI", 9))
        self.cancel_btn.pack(side="right")
        self.cancel_btn.config(state="disabled")
        self.status_label = self._label(status_row, "Prêt.", 10, color=MUTED,
                                        anchor="w", justify="left", wraplength=560)
        self.status_label.pack(side="left", fill="x", expand=True)
        status_row.bind("<Configure>", lambda e: self.status_label.config(
            wraplength=max(200, e.width - 130)))

        self.log_text = tk.Text(footer, height=3, bg=CARD, fg=LOG_FG, relief="flat",
                                font=("Consolas", 9), state="disabled", bd=0,
                                highlightthickness=0, padx=8, pady=6)
        self.log_text.pack(fill="x", pady=(6, 0))

        # --- Onglets
        self.notebook = ttk.Notebook(outer)
        self.notebook.pack(fill="both", expand=True)
        tab_dl = tk.Frame(self.notebook, bg=BG)
        tab_search = tk.Frame(self.notebook, bg=BG)
        tab_hist = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab_dl, text="⬇️  Télécharger un lien")
        self.notebook.add(tab_search, text="🔍  Rechercher")
        self.notebook.add(tab_hist, text="🕘  Historique")
        tab_auto = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab_auto, text="⚙️  Automation")
        self._build_download_tab(tab_dl)
        self._build_search_tab(tab_search)
        self._build_history_tab(tab_hist)
        self._build_automation_tab(tab_auto)

        # --- Bouton thème clair/sombre dans l'en-tête
        self._button(outer, "☀️ / 🌙", self.toggle_theme, padx=10, pady=8,
                     font=("Segoe UI", 11, "bold")).pack(side="right", padx=(0, 8))

    # ------------------------------------------------------------- Thème
    def _load_theme(self):
        """Charge le thème enregistré, sinon suit Windows."""
        self.dark = True
        try:
            cfg = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                               "JohnsonDownload", "theme.txt")
            if os.path.isfile(cfg):
                self.dark = open(cfg).read().strip() == "dark"
            else:
                import winreg
                k = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                   r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
                val, _ = winreg.QueryValueEx(k, "AppsUseLightTheme")
                self.dark = not val
        except Exception:
            pass
        self._apply_theme()

    def _apply_theme(self):
        global BG, CARD, TEXT, MUTED, BORDER, LOG_FG, BADGE_BG, BADGE_FG
        if self.dark:
            BG, CARD, TEXT, MUTED = "#0f1220", "#1b1f33", "#e8ebff", "#8a90b0"
            BORDER, LOG_FG = "#2b3050", "#c8ccf0"
            BADGE_BG, BADGE_FG = "#243b66", "#9db8ff"
        else:
            BG, CARD, TEXT, MUTED = "#f4f6fb", "#ffffff", "#1a1d29", "#6a7090"
            BORDER, LOG_FG = "#d8dcec", "#3a3f5c"
            BADGE_BG, BADGE_FG = "#dbe6ff", "#2a4d9f"

    def toggle_theme(self):
        self.dark = not self.dark
        try:
            cfg = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                               "JohnsonDownload", "theme.txt")
            os.makedirs(os.path.dirname(cfg), exist_ok=True)
            open(cfg, "w").write("dark" if self.dark else "light")
        except Exception:
            pass
        self._apply_theme()  # met à jour les globales BG/CARD/TEXT avant reconstruction
        # Reconstruire l'interface (méthode simple et fiable)
        for w in self.root.winfo_children():
            w.destroy()
        self.root.configure(bg=BG)
        self.action_buttons.clear()
        self._build_styles()
        self._build_ui()

    # ------------------------------------------------------------- File d'attente
    def pro_active(self):
        return bool(licensing and licensing.is_pro())

    def add_to_queue(self, url, fmt, title=""):
        limit = 0 if self.pro_active() else FREE_QUEUE_LIMIT
        if limit and len(self.queue) + len(self.active_downloads) >= limit:
            if messagebox.askyesno(
                    APP_NAME,
                    f"La version gratuite limite la file à {FREE_QUEUE_LIMIT} éléments.\n\n"
                    "Passer à Pro (file illimitée, playlists complètes) ?"):
                self.show_license()
            return
        self.queue.append({"url": url, "fmt": fmt, "title": title})
        self.log(f"Ajouté à la file ({len(self.queue)}) : {title or url}")
        if not self.queue_running:
            self._run_queue()

    def _run_queue(self):
        """Lance les téléchargements de la file — en parallèle pour les Pro."""
        if not self.queue:
            self.queue_running = False
            self.set_status("File d'attente terminée.", GREEN)
            return
        self.queue_running = True
        max_slots = PRO_PARALLEL if self.pro_active() else 1
        while len(self.active_downloads) < max_slots and self.queue:
            item = self.queue.pop(0)
            self.active_downloads.append(item)
            self.set_status(f"File : {len(self.queue) + len(self.active_downloads)} "
                            f"élément(s) en cours…", MUTED)
            threading.Thread(target=self._download,
                             args=(item["url"], item["fmt"], True),
                             daemon=True).start()
            if max_slots == 1:
                break

    # ------------------------------------------------------------- Historique
    def _build_history_tab(self, tab):
        pad = tk.Frame(tab, bg=BG)
        pad.pack(fill="both", expand=True, padx=4, pady=14)
        head = tk.Frame(pad, bg=BG)
        head.pack(fill="x")
        self._label(head, "🕘  Historique des téléchargements", 13, True).pack(side="left")
        self._button(head, "📤 Export CSV", self.export_history, padx=10, pady=4,
                     font=("Segoe UI", 9)).pack(side="right", padx=(0, 6))
        self._button(head, "🗑 Vider", self.clear_history, padx=10, pady=4,
                     font=("Segoe UI", 9)).pack(side="right")
        # Barre de recherche dans l'historique
        srow = tk.Frame(pad, bg=BG)
        srow.pack(fill="x", pady=(8, 0))
        self.hist_search_var = tk.StringVar()
        e = self._entry(srow, font=("Segoe UI", 10))
        e.pack(side="left", fill="x", expand=True, ipady=5)
        e.insert(0, "")
        e.configure(textvariable=self.hist_search_var)
        self.hist_search_var.trace_add("write", lambda *a: self._refresh_history())
        self._label(srow, "🔍 Filtrer :", 9, color=MUTED).pack(side="left")
        cols = ("title", "fmt", "url")
        table = tk.Frame(pad, bg=CARD)
        table.pack(fill="both", expand=True, pady=(10, 0))
        self.hist_tree = ttk.Treeview(table, columns=cols, show="headings",
                                      selectmode="browse", height=10)
        self.hist_tree.heading("title", text="Fichier")
        self.hist_tree.heading("fmt", text="Format")
        self.hist_tree.heading("url", text="Lien source")
        self.hist_tree.column("title", width=260, anchor="w")
        self.hist_tree.column("fmt", width=90, anchor="center")
        self.hist_tree.column("url", width=280, anchor="w")
        sb = ttk.Scrollbar(table, orient="vertical", command=self.hist_tree.yview)
        self.hist_tree.configure(yscrollcommand=sb.set)
        self.hist_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        row = tk.Frame(pad, bg=BG)
        row.pack(fill="x", pady=(8, 0))
        self._button(row, "🛂 Passport", self.show_passport, bg=PINK, fg="white",
                     hover="#c93a74").pack(side="right", padx=(6, 0))
        self._button(row, "🔁 Retélécharger la sélection",
                     self.redownload_history, bg=ACCENT, fg="white").pack(side="right")
        self._button(row, "📁 Ajouter à une collection", self.add_to_collection_ui,
                     padx=10).pack(side="right", padx=(6, 0))

    def show_passport(self):
        """Download Passport (CDC §7.A) + Timeline (§7.B)."""
        sel = self.hist_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Sélectionnez d'abord un élément de l'historique.")
            return
        h = self.history[int(sel[0])]
        p = store.get_passport(h["title"]) if HAS_MODULES else None
        if not p:
            messagebox.showinfo(APP_NAME, "Aucune fiche détaillée pour cet élément.")
            return
        from core.inspector import human_size
        lines = [f"📄 Fichier   : {p['title']}",
                 f"🔗 URL       : {p['url'] or '—'}",
                 f"📅 Date      : {p['created_at']}",
                 f"📦 Taille    : {human_size(p['size'] or 0)}",
                 f"🔐 SHA-256   : {p['sha256'] or '—'}",
                 f"💾 Dossier   : {p['path'] or '—'}",
                 "", "🕘 Chronologie :"]
        for e in p["events"]:
            lines.append(f"  • {e['at']} — {e['kind']} {e['detail']}")
        messagebox.showinfo("🛂 Download Passport", "\n".join(lines))

    def add_to_collection_ui(self):
        """Download Collections (CDC §7.C)."""
        sel = self.hist_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Sélectionnez d'abord un élément de l'historique.")
            return
        h = self.history[int(sel[0])]
        colls = store.list_collections() if HAS_MODULES else []
        dlg = tk.Toplevel(self.root)
        dlg.title("📁 Collections")
        dlg.configure(bg=BG)
        dlg.transient(self.root)
        self._label(dlg, "Ajouter à une collection :", 11, True).pack(padx=18, pady=(16, 8))
        var = tk.StringVar(value=colls[0] if colls else "")
        cb = ttk.Combobox(dlg, textvariable=var, values=colls + ["➕ Nouvelle collection..."],
                          state="readonly", width=30)
        cb.pack(padx=18)

        def confirm():
            name = var.get()
            if name == "➕ Nouvelle collection..." or not name:
                name = ""
            if not name:
                dlg.destroy()
                return
            store.create_collection(name)
            store.add_to_collection(name, h["title"])
            self.log(f"Ajouté à la collection « {name} » : {h['title']}")
            messagebox.showinfo(APP_NAME, f"✅ Ajouté à la collection « {name} »")
            dlg.destroy()
        self._button(dlg, "✅ Ajouter", confirm, bg=ACCENT, fg="white"
                     ).pack(pady=14)

    def add_history(self, title, url, fmt):
        self.history.insert(0, {"title": title, "url": url, "fmt": fmt})
        self.history = self.history[:100]
        try:
            self._refresh_history()
        except Exception:
            pass

    def _refresh_history(self):
        if not hasattr(self, "hist_tree"):
            return
        self.hist_tree.delete(*self.hist_tree.get_children())
        filt = ""
        try:
            filt = self.hist_search_var.get().lower()
        except Exception:
            pass
        for i, h in enumerate(self.history):
            if filt and filt not in h["title"].lower() and filt not in h["url"].lower():
                continue
            self.hist_tree.insert("", "end", iid=str(i),
                                  values=(h["title"], h["fmt"], h["url"]))

    def export_history(self):
        if not self.history:
            messagebox.showinfo(APP_NAME, "L'historique est vide.")
            return
        from tkinter import filedialog
        import csv
        f = filedialog.asksaveasfilename(defaultextension=".csv",
                                         filetypes=[("CSV", "*.csv")],
                                         initialfile="historique_johnson.csv")
        if not f:
            return
        with open(f, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["Fichier", "Format", "Lien source"])
            for h in self.history:
                w.writerow([h["title"], h["fmt"], h["url"]])
        self.log(f"Historique exporté : {f}")
        messagebox.showinfo(APP_NAME, f"✅ Historique exporté :\n{f}")

    def clear_history(self):
        self.history.clear()
        self._refresh_history()

    def redownload_history(self):
        sel = self.hist_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Sélectionnez d'abord un élément de l'historique.")
            return
        h = self.history[int(sel[0])]
        self._start(h["url"], h["fmt"])

    # ------------------------------------------------------ Automation Studio
    def _build_automation_tab(self, tab):
        """Automation Studio (CDC §6) : règles sans programmer."""
        pad = tk.Frame(tab, bg=BG)
        pad.pack(fill="both", expand=True, padx=4, pady=14)
        head = tk.Frame(pad, bg=BG)
        head.pack(fill="x")
        self._label(head, "⚙️  Automation Studio", 13, True).pack(side="left")
        self._label(pad, "Règles « Quand un téléchargement se termine → action ».",
                    9, color=MUTED).pack(anchor="w", pady=(6, 8))

        cols = ("name", "desc", "state")
        table = tk.Frame(pad, bg=CARD)
        table.pack(fill="both", expand=True)
        self.auto_tree = ttk.Treeview(table, columns=cols, show="headings",
                                      selectmode="browse", height=8)
        self.auto_tree.heading("name", text="Règle")
        self.auto_tree.heading("desc", text="Action")
        self.auto_tree.heading("state", text="État")
        self.auto_tree.column("name", width=200, anchor="w")
        self.auto_tree.column("desc", width=300, anchor="w")
        self.auto_tree.column("state", width=90, anchor="center")
        sb = ttk.Scrollbar(table, orient="vertical", command=self.auto_tree.yview)
        self.auto_tree.configure(yscrollcommand=sb.set)
        self.auto_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        row = tk.Frame(pad, bg=BG)
        row.pack(fill="x", pady=(8, 0))
        self._button(row, "▶️ / ⏸ Basculer", self.toggle_rule,
                     bg=ACCENT, fg="white").pack(side="right", padx=(6, 0))
        self._button(row, "↺ Réinitialiser", self.reset_rules).pack(side="right")
        self._refresh_automation()

    def _refresh_automation(self):
        if not hasattr(self, "auto_tree"):
            return
        self.auto_tree.delete(*self.auto_tree.get_children())
        DESC = {"move_to_category": "Classe dans Vidéos/Musique/Images…",
                "compute_sha256": "Calcule l'empreinte SHA-256",
                "notify": "Notification Windows",
                "write_log": "Écrit dans le journal"}
        for i, r in enumerate(auto.load_rules() if HAS_MODULES else []):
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

    def toggle_rule(self):
        sel = self.auto_tree.selection()
        if not sel:
            messagebox.showinfo(APP_NAME, "Sélectionnez d'abord une règle.")
            return
        rules = auto.load_rules()
        r = rules[int(sel[0])]
        r["enabled"] = not r.get("enabled", False)
        auto.save_rules(rules)
        self._refresh_automation()
        self.log(f"⚙ Règle « {r['name']} » "
                 + ("activée" if r["enabled"] else "désactivée"))

    def reset_rules(self):
        auto.save_rules([dict(r) for r in auto.DEFAULT_RULES])
        self._refresh_automation()
        self.log("⚙ Règles réinitialisées aux valeurs par défaut.")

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
        self._button(row, "🔍 Inspecter", self.inspect_link,
                     padx=10, pady=8, font=("Segoe UI", 9, "bold")
                     ).pack(side="left", padx=(6, 0))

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

    def inspect_link(self):
        """Link Inspector (CDC §5.2) : analyse le lien avant téléchargement."""
        from core.inspector import human_size, inspect_url
        url = normalize_url(self.url_entry.get())
        if not url:
            messagebox.showwarning(APP_NAME, "Collez d'abord un lien à analyser.")
            return
        self.set_status("Analyse du lien...", MUTED)

        def worker():
            info = inspect_url(url)
            def _show():
                lines = [f"Domaine : {info['domain'] or '—'}",
                         f"Protocole : {info['protocol'] or '—'}",
                         f"Type : {info['kind'] or info['content_type'] or 'inconnu'}",
                         f"Fichier annoncé : {info['filename'] or '—'}",
                         f"Taille annoncée : {human_size(info['size']) or 'inconnue'}",
                         f"Redirections : {info['redirects']}",
                         f"État : {'✅ accessible' if info['ok'] else '❌ ' + (info['error'] or 'inaccessible')}"]
                if info["warnings"]:
                    lines.append("")
                    lines += ["⚠ " + w for w in info["warnings"]]
                messagebox.showinfo("🔍 Link Inspector", "\n".join(lines))
                self.set_status("Analyse terminée." if info["ok"] else "⚠ Le lien pose problème.",
                                GREEN if info["ok"] else MUTED)
            self.root.after(0, _show)
        threading.Thread(target=worker, daemon=True).start()

    # ---- Onglet 2 : recherche réelle
    def _build_search_tab(self, tab):
        pad = tk.Frame(tab, bg=BG)
        pad.pack(fill="both", expand=True, padx=4, pady=18)

        row = tk.Frame(pad, bg=BG)
        row.pack(fill="x")
        self.search_entry = self._entry(row)
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=9)
        self.search_entry.bind("<Return>", lambda e: self.start_search())
        self.source_var = tk.StringVar(value="Tout (toutes plateformes)")
        ttk.Combobox(row, textvariable=self.source_var, values=list(SEARCH_SOURCES),
                     state="readonly", width=20, font=("Segoe UI", 10)).pack(side="left", padx=(8, 0))
        self.search_btn = self._button(row, "🔍 Rechercher", self.start_search,
                                       bg=ACCENT, fg="white", action=True)
        self.search_btn.pack(side="left", padx=(8, 0))

        self.results_info = self._label(pad, "Tapez un mot-clé — résultats affichés en cartes avec image.",
                                        9, color=MUTED)
        self.results_info.pack(anchor="w", pady=(8, 4))

        bottom = tk.Frame(pad, bg=BG)
        bottom.pack(side="bottom", fill="x", pady=(6, 0))
        self.search_format_var = tk.StringVar(value=FMT_BEST)
        self._label(bottom, "Format : ", 9, color=MUTED).pack(side="left")
        ttk.Combobox(bottom, textvariable=self.search_format_var, values=FORMATS_SEARCH,
                     state="readonly", width=22, font=("Segoe UI", 10)).pack(side="left", padx=(4, 0))
        self._label(bottom, "→ Chaque carte a son bouton « Télécharger »", 9,
                    color=MUTED).pack(side="right")
        self.sel_row = bottom  # référence pour placer la pagination juste au-dessus

        # ---- Zone cartes + pagination
        self.cards_canvas = tk.Canvas(pad, bg=BG, highlightthickness=0, bd=0)
        self.cards_scroll = ttk.Scrollbar(pad, orient="vertical", command=self.cards_canvas.yview)
        self.cards_inner = tk.Frame(self.cards_canvas, bg=BG)
        self.cards_inner.bind("<Configure>",
                              lambda e: self.cards_canvas.configure(
                                  scrollregion=self.cards_canvas.bbox("all")))
        self.cards_window = self.cards_canvas.create_window(
            (0, 0), window=self.cards_inner, anchor="nw")
        self.cards_inner.bind("<Enter>", lambda e: self.cards_canvas.bind_all(
            "<MouseWheel>", self._on_cards_wheel))
        self.cards_inner.bind("<Leave>", lambda e: self.cards_canvas.unbind_all("<MouseWheel>"))
        self.cards_canvas.bind("<Configure>", self._on_canvas_resize)
        self.cards_canvas.configure(yscrollcommand=self.cards_scroll.set)
        self.cards_canvas.pack(side="left", fill="both", expand=True)
        self.cards_scroll.pack(side="right", fill="y")

        # ---- Pagination (AFFICHÉE EN BAS des résultats)
        self.pages_frame = tk.Frame(pad, bg=BG)
        self.pages_frame.pack(side="bottom", fill="x", pady=(10, 0), before=self.sel_row)
        self.all_results = []
        self.current_page = 0
        self.card_images = {}  # ref pour éviter le GC

    @staticmethod
    def _cols_for_width(w):
        """1 colonne en fenêtre étroite, 2 en moyenne, 3 en grande."""
        if w < 860:
            return 1
        if w < 1280:
            return 2
        return 3

    def _on_canvas_resize(self, event):
        self.cards_canvas.itemconfig(self.cards_window, width=event.width)
        cols = self._cols_for_width(event.width)
        if cols != self._cols and self.all_results:
            if self._relayout_job:
                self.root.after_cancel(self._relayout_job)
            self._relayout_job = self.root.after(120, self._relayout_cards)
        elif not self.all_results:
            self._cols = cols

    def _relayout_cards(self):
        """Replace les cartes existantes dans la nouvelle grille (sans réseau)."""
        self._relayout_job = None
        cols = self._cols_for_width(self.cards_canvas.winfo_width())
        self._cols = cols
        for c in range(4):
            self.cards_inner.columnconfigure(c, weight=1 if c < cols else 0,
                                             uniform="card" if c < cols else "")
        for i, card in enumerate(self.cards_inner.winfo_children()):
            row, col = divmod(i, cols)
            card.grid_configure(row=row, column=col)

    def _on_cards_wheel(self, event):
        self.cards_canvas.yview_scroll(int(-event.delta / 120), "units")

    def show_page(self, page):
        """Affiche les résultats de la page courante (déjà récupérés du réseau)."""
        results = self.all_results  # la tranche réseau a déjà été faite dans _search
        self.current_page = page
        for w in self.cards_inner.winfo_children():
            w.destroy()
        self.card_images.clear()

        cols = self._cols_for_width(self.cards_canvas.winfo_width())
        self._cols = cols
        for c in range(4):
            self.cards_inner.columnconfigure(c, weight=1 if c < cols else 0,
                                             uniform="card" if c < cols else "")
        for i, r in enumerate(results):
            row, col = divmod(i, cols)
            self._make_card(self.cards_inner, i, r, row, col)

        # Pagination 1 > 2 > 3 ... — style Google : chaque page interroge le réseau
        for w in self.pages_frame.winfo_children():
            w.destroy()
        if self.all_results:  # page non vide -> il peut y avoir une suite
            self._label(self.pages_frame, "Page :", 9, color=MUTED
                        ).pack(side="left", padx=(0, 6))
            start_p = max(0, page - 2)
            for p in range(start_p, start_p + 5):  # fenêtre de 5 pages comme Google
                b = self._button(self.pages_frame, str(p + 1),
                                 lambda q=p: self.start_search(page=q), padx=10, pady=3,
                                 font=("Segoe UI", 9),
                                 bg=ACCENT if p == page else CARD,
                                 fg="white" if p == page else TEXT)
                b.pack(side="left", padx=2)
            if page > 0:
                self._button(self.pages_frame, "‹",
                             lambda q=page - 1: self.start_search(page=q),
                             padx=8, pady=3, font=("Segoe UI", 10, "bold")).pack(
                    side="left", padx=2)
            if len(self.all_results) >= SEARCH_COUNT:  # page pleine -> suite probable
                self._button(self.pages_frame, "›",
                             lambda q=page + 1: self.start_search(page=q),
                             padx=8, pady=3, font=("Segoe UI", 10, "bold"),
                             bg=ACCENT, fg="white").pack(side="left", padx=2)
        self.cards_canvas.yview_moveto(0)

    def _make_card(self, parent, index, r, row, col):
        """Une carte : grande image à gauche, titre + chaîne + durée + type à droite."""
        card = tk.Frame(parent, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        parent.columnconfigure(col, weight=1)

        # --- Zone image (180x102, style YouTube)
        holder_box = tk.Frame(card, bg=BORDER, width=180, height=102)
        holder_box.pack_propagate(False)
        holder_box.pack(side="left", padx=8, pady=8)
        holder = tk.Label(holder_box, text="⏳", bg=BORDER, fg=MUTED,
                          font=("Segoe UI", 18))
        holder.pack(fill="both", expand=True)

        # --- Infos (responsive : la largeur du texte suit la fenetre)
        info = tk.Frame(card, bg=CARD)
        info.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=8)
        title_lbl = self._label(info, r.get("title") or "(sans titre)", 11, True,
                                justify="left", anchor="nw")
        title_lbl.pack(anchor="w", fill="x", pady=(0, 4))
        meta = " | ".join(x for x in (r.get("channel"), r.get("duration")) if x)
        self._label(info, meta or "—", 9, color=MUTED).pack(anchor="w")
        badge = tk.Label(info, text=r.get("kind", "Vidéo"), bg=BADGE_BG, fg=BADGE_FG,
                         font=("Segoe UI", 8, "bold"), padx=6, pady=2)
        badge.pack(anchor="w", pady=(4, 0))

        # Boutons sur UNE ligne, alignes en bas de la carte
        btn_row = tk.Frame(info, bg=CARD)
        btn_row.pack(side="bottom", anchor="w", pady=(6, 0))
        self._button(btn_row, "⬇️ Télécharger",
                     lambda idx=index: self._download_index(idx),
                     bg=GREEN, fg="white", hover="#27ae60", padx=10, pady=5,
                     font=("Segoe UI", 9, "bold")).pack(side="left")
        self._button(btn_row, "👁 Voir",
                     lambda idx=index: self._preview_index(idx),
                     bg=ACCENT, fg="white", hover="#2980b9", padx=10, pady=5,
                     font=("Segoe UI", 9, "bold")).pack(side="left", padx=(6, 0))
        self._button(btn_row, "➕ File",
                     lambda idx=index: self._queue_index(idx),
                     padx=10, pady=5, font=("Segoe UI", 9)
                     ).pack(side="left", padx=(6, 0))

        def _retitle(event, lbl=title_lbl, _card=card):
            # wraplength suit la largeur reelle de la carte (responsive)
            w = _card.winfo_width() - 180 - 16 - 8 - 24
            if w > 100:
                lbl.config(wraplength=w)
        card.bind("<Configure>", _retitle)

        # --- Chargement de la grande image en arrière-plan
        thumb = r.get("thumb")
        if thumb:
            threading.Thread(target=self._load_card_image,
                             args=(holder, thumb), daemon=True).start()
        else:
            holder.config(text="🎵" if "Audio" in str(r.get("kind", "")) else "🖼")

    def _load_card_image(self, holder, url):
        # Téléchargement + redimensionnement dans ce thread ; le PhotoImage est
        # créé dans le thread Tk principal (obligatoire pour l'exe PyInstaller).
        def _fallback(symbol="🖼"):
            def _f():
                if holder.winfo_exists():
                    holder.config(text=symbol)
            self.root.after(0, _f)

        try:
            img = self._pil_cache.get(url)
            if img is None:
                from PIL import Image
                import io
                headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                data = requests.get(url, headers=headers, timeout=12).content
                img = Image.open(io.BytesIO(data)).convert("RGB")
                img.thumbnail((180, 102), Image.LANCZOS)
                self._pil_cache[url] = img
        except ImportError:
            self.root.after(0, lambda: self.log(
                "Pillow manquant : les miniatures sont désactivées (pip install pillow)."))
            _fallback()
            return
        except Exception:
            _fallback()
            return

        def _do():
            if not holder.winfo_exists():
                return
            try:
                from PIL import ImageTk
                photo = ImageTk.PhotoImage(img)
            except Exception:
                _fallback()
                return
            self.card_images[id(holder)] = photo
            holder.config(image=photo, text="")
        self.root.after(0, _do)

    def _preview_index(self, index):
        """Apercu SANS telecharger : titre, description, duree + la vignette."""
        if index >= len(self.all_results):
            return
        item = self.all_results[index]
        self._open_preview(item)

    def _open_preview(self, item):
        win = tk.Toplevel(self.root)
        win.title("Aperçu — Johnson Download")
        win.geometry("520x520")
        win.configure(bg=CARD)
        win.transient(self.root)

        top = tk.Frame(win, bg=CARD)
        top.pack(fill="x", padx=12, pady=10)
        img_lbl = tk.Label(top, text="⏳ Chargement de l'aperçu...", bg=BORDER,
                           fg=MUTED, font=("Segoe UI", 12), width=44, height=11)
        img_lbl.pack(fill="x", expand=True)

        body = tk.Frame(win, bg=CARD)
        body.pack(fill="both", expand=True, padx=12)
        title_lbl = self._label(body, item.get("title") or "(sans titre)", 13, True,
                                justify="left")
        title_lbl.pack(anchor="w", fill="x", pady=(0, 4))
        meta_lbl = self._label(body, "Lecture des informations...", 9, color=MUTED,
                               justify="left")
        meta_lbl.pack(anchor="w", fill="x", pady=(0, 6))
        desc_lbl = self._label(body, "", 9, justify="left")
        desc_lbl.pack(anchor="w", fill="both", expand=True)

        def _reflow(event=None, _w=win, _t=title_lbl, _m=meta_lbl, _d=desc_lbl):
            # Responsive : le texte epouse la largeur reelle de la fenetre
            w = _w.winfo_width() - 40
            if w > 160:
                for l in (_t, _m, _d):
                    l.config(wraplength=w)
        win.bind("<Configure>", _reflow)

        btns = tk.Frame(win, bg=CARD)
        btns.pack(fill="x", padx=12, pady=10)
        url = item.get("url", "")
        self._button(btns, "⬇️ Télécharger maintenant",
                     lambda: (win.destroy(), self._start(url, self.search_format_var.get())),
                     bg=GREEN, fg="white", hover="#27ae60",
                     padx=12, pady=6, font=("Segoe UI", 9, "bold")).pack(side="left")
        self._button(btns, "➕ Ajouter à la file",
                     lambda: (win.destroy(), self.add_to_queue(
                         url, self.search_format_var.get(), item.get("title", ""))),
                     padx=12, pady=6, font=("Segoe UI", 9)).pack(side="left", padx=6)
        self._button(btns, "Fermer", win.destroy,
                     padx=12, pady=6).pack(side="right")

        def _load_preview():
            # 1. Grande vignette (haute qualite maxresdefault si possible)
            big_url = item.get("thumb") or ""
            if "i.ytimg.com" in big_url:
                big_url = big_url.replace("mqdefault", "maxresdefault")
            img = None
            if big_url:
                try:
                    data = requests.get(
                        big_url, headers={"User-Agent": "Mozilla/5.0"},
                        timeout=12).content
                    from PIL import Image
                    import io
                    img = Image.open(io.BytesIO(data)).convert("RGB")
                    if img.size[0] < 200:
                        raise ValueError("trop petite")
                    img.thumbnail((460, 260), Image.LANCZOS)
                except Exception:
                    img = None

            def _show_img():
                if not img_lbl.winfo_exists():
                    return
                if img is not None:
                    try:
                        from PIL import ImageTk
                        photo = ImageTk.PhotoImage(img)
                        img_lbl._photo = photo  # garder une reference
                        img_lbl.config(image=photo, text="", width=460, height=260)
                        img_lbl.pack_configure(fill="x", expand=True)
                    except Exception:
                        pass
                else:
                    img_lbl.config(text="Aperçu d'image indisponible")
            self.root.after(0, _show_img)

            # 2. Infos reelles via yt-dlp (sans telecharger le media)
            desc, meta = "", ""
            if HAS_YTDLP:
                try:
                    opts = {"quiet": True, "no_warnings": True,
                            "skip_download": True, "noplaylist": True}
                    with yt_dlp.YoutubeDL(opts) as ydl:
                        info = ydl.extract_info(url, download=False)
                    dur = format_duration(info.get("duration"))
                    views = info.get("view_count")
                    up = info.get("uploader") or info.get("channel") or ""
                    bits = [x for x in (up, dur,
                            f"{views:,} vues".replace(",", " ") if views else "") if x]
                    meta = " | ".join(bits) if bits else url
                    desc = (info.get("description") or "").strip()
                    if len(desc) > 600:
                        desc = desc[:600] + "…"
                except Exception as ex:
                    meta = ("Aperçu indisponible pour ce lien (la lecture se "
                            "fera normalement au téléchargement).")

            def _show_info():
                if not meta_lbl.winfo_exists():
                    return
                meta_lbl.config(text=meta or url)
                desc_lbl.config(text=desc or "Pas de description.")
            self.root.after(0, _show_info)

        threading.Thread(target=_load_preview, daemon=True).start()

    def _download_index(self, index):
        if index >= len(self.all_results):
            return
        item = self.all_results[index]
        if self.busy or self.active_downloads:
            # Téléchargement en cours : mise en file au lieu de refuser.
            self.add_to_queue(item["url"], self.search_format_var.get(),
                              item.get("title", ""))
            self.set_status("Ajouté à la file d'attente ✔", GREEN)
            return
        self._start(item["url"], self.search_format_var.get())

    def _queue_index(self, index):
        if index >= len(self.all_results):
            return
        item = self.all_results[index]
        self.add_to_queue(item["url"], self.search_format_var.get(), item.get("title", ""))

    def _on_cards_wheel_cleanup(self):
        pass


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
        tk.Label(card, text="📱  Numéro de soutien", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=14, pady=(10, 0))
        tk.Label(card, text=SUPPORT_NUMBER, bg=CARD, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=14)
        copied = tk.Label(card, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 9))

        def copy_number():
            self.root.clipboard_clear()
            self.root.clipboard_append(SUPPORT_NUMBER.replace(" ", ""))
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
        # Les boutons restent actifs : les nouveaux liens partent en file d'attente
        # au lieu d'être refusés. Seul le bouton Annuler suit l'état.
        self.busy = busy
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
        if ok:
            notify_windows(APP_NAME, msg.replace("✅ ", ""))  # toast Windows
        def _do():
            self.set_busy(False)
            if ok:
                self.set_status(msg, GREEN)
                # Download Passport allégé : SHA-256 du dernier fichier (CDC §7.A)
                if HAS_MODULES and self._last_path and os.path.isfile(self._last_path):
                    try:
                        digest = sha256_file(self._last_path)
                        store.add_history(
                            os.path.basename(self._last_path), self._last_url or "",
                            self._last_fmt or "", digest,
                            os.path.getsize(self._last_path), self._last_path)
                    except Exception as e:
                        self.log(f"SHA-256 impossible : {e}")
            elif ok is None:
                self.set_status(msg, MUTED)
            elif ok is None:
                self.set_status(msg, MUTED)
            else:
                self.set_status(msg, RED)
                messagebox.showerror(APP_NAME, msg)
            self.log(msg)
            if ok and "✅" in msg:
                self.add_history(msg.split("✅", 1)[1].strip(" :"), self._last_url or "", self._last_fmt or "")
        self.root.after(0, _do)

    # ------------------------------------------------------------- Recherche
    def start_search(self, page=0):
        if self.busy:
            return
        # Page demandée par la pagination (1›2›3) : on recharge depuis le réseau
        if hasattr(self, "_last_query") and page and self._last_query:
            query = self._last_query
        else:
            query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning(APP_NAME, "Tapez d'abord un mot-clé à rechercher.")
            return
        # Si l'utilisateur a collé une URL, télécharger directement
        if re.match(r"^https?://", query):
            self._start(query, self.search_format_var.get())
            return
        if not HAS_YTDLP:
            messagebox.showerror(APP_NAME, "yt-dlp manquant. Lancez : pip install yt-dlp")
            return
        self._last_query = query
        self.set_busy(True)
        self.cancel_btn.config(state="disabled")
        self.progress.configure(value=0)
        self.set_status(f"Recherche de « {query} »...", MUTED)
        threading.Thread(target=self._search, args=(query, self.source_var.get(), page),
                         daemon=True).start()

    def _search(self, query, source, page=0):
        prefix = SEARCH_SOURCES.get(source, "ytsearch")
        try:
            opts = {"quiet": True, "no_warnings": True,
                    "extract_flat": True, "skip_download": True}
            per_source = SEARCH_COUNT  # 20 par plateforme
            n_pages_shown = 5          # jusqu'à 5 pages (100 résultats)
            # Pour la page N : on récupère (N+1)*20 résultats et on garde la tranche
            want = (page + 1) * per_source
            entries = []
            source_lists = []
            with yt_dlp.YoutubeDL(opts) as ydl:
                if prefix == "all":
                    # Toutes plateformes : fusion en parallèle des sources supportées
                    import concurrent.futures
                    def fetch(key):
                        try:
                            sub = ydl.extract_info(f"{key[:-2]}{want}:{query}", download=False)
                            return (sub or {}).get("entries") or []
                        except Exception:
                            return []
                    with concurrent.futures.ThreadPoolExecutor(
                            max_workers=len(SEARCH_ALL_SOURCES)) as ex:
                        source_lists = list(ex.map(fetch, SEARCH_ALL_SOURCES))
                else:
                    info = ydl.extract_info(f"{prefix}{want}:{query}", download=False)
                    entries = (info or {}).get("entries") or []
            # Tranche correspondant à la page demandée
            if prefix != "all":
                entries = entries[page * per_source:want]
            else:
                # Fusion « Tout » : tranche de chaque source, puis alternance
                groups = [lst[page * per_source:want] for lst in source_lists]
                entries = []
                for i in range(max((len(g) for g in groups), default=0)):
                    for g in groups:
                        if i < len(g):
                            entries.append(g[i])
            results = []
            for e in entries:
                if not e:
                    continue
                url = e.get("webpage_url") or e.get("url") or ""
                ie = e.get("ie_key") or e.get("extractor") or ""
                if not url.startswith("http") and e.get("id") and "youtube" in str(ie).lower():
                    url = "https://www.youtube.com/watch?v=" + e["id"]
                if not url.startswith("http"):
                    continue
                dur = e.get("duration")
                size_mb = ""
                if e.get("filesize") or e.get("filesize_approx"):
                    size_mb = f"{round((e.get('filesize') or e.get('filesize_approx')) / 1e6)} Mo"
                kind = {"youtube": "Vidéo YouTube", "soundcloud": "Audio",
                        "dailymotion": "Vidéo", "tiktok": "Vidéo TikTok",
                        "vimeo": "Vidéo", "twitch": "Live Twitch",
                        "bandcamp": "Musique", "rumble": "Vidéo",
                        "bilibili": "Vidéo"}.get(str(ie).split(":")[-1].lower(),
                                                 "Vidéo" if dur else "Média")
                meta2 = " / ".join(x for x in (format_duration(dur), size_mb) if x)
                # extract_flat ne fournit PAS de thumbnail -> construire pour YouTube
                eid = e.get("id") or ""
                thumb = e.get("thumbnail") or ""
                if not thumb and eid and "youtube" in str(ie).lower():
                    thumb = f"https://i.ytimg.com/vi/{eid}/mqdefault.jpg"
                elif not thumb and "soundcloud" in str(ie).lower():
                    # SoundCloud flat : pas de vignette -> artwork_url si présent,
                    # sinon la carte reste avec le placeholder ⏳ (graceful)
                    thumb = e.get("artwork_url") or ""
                results.append({
                    "title": (e.get("title") or "").strip() or "(sans titre)",
                    "channel": e.get("channel") or e.get("uploader") or "",
                    "duration": meta2,
                    "kind": kind,
                    "url": url,
                    "thumb": thumb,
                })
            self.root.after(0, lambda: self._show_results(query, results, page))
        except Exception as e:
            self.root.after(0, lambda: self._search_failed(str(e)))

    def _show_results(self, query, results, page=0):
        self.all_results = results
        self.card_images.clear()
        self.set_busy(False)
        if results:
            self.results_info.config(
                text=f"{len(results)} résultats pour « {query} » — grandes cartes avec image, "
                     f"clic sur « Télécharger » pour choisir un résultat.")
            self.set_status("Recherche terminée.", GREEN)
            self.show_page(page)
        else:
            for w in self.cards_inner.winfo_children():
                w.destroy()
            for w in self.pages_frame.winfo_children():
                w.destroy()
            self.results_info.config(text=f"Aucun résultat pour « {query} ».")
            self.set_status("Aucun résultat.", MUTED)

    def _search_failed(self, err):
        self.set_busy(False)
        self.set_status("La recherche a échoué (vérifiez votre connexion).", RED)
        self.log(f"Erreur de recherche : {err}")

    # ----------------------------------------------------------- Téléchargement
    def start_link_download(self):
        url = normalize_url(self.url_entry.get())
        if not url:
            messagebox.showwarning(APP_NAME, "Collez d'abord un lien.")
            return
        if self.busy or self.active_downloads:
            # Un téléchargement est en cours : on ajoute à la file au lieu de refuser.
            self.add_to_queue(url, self.format_var.get(), "")
            messagebox.showinfo(
                APP_NAME,
                "Téléchargement en cours : votre lien a été ajouté à la file "
                "d'attente. Il démarre dès qu'une place se libère.")
            return
        self._start(url, self.format_var.get())

    def _start(self, url, fmt):
        self.cancel_flag = False
        self._last_url = url
        self._last_fmt = fmt
        self._last_path = ""
        self.set_busy(True)
        self.progress.configure(value=0)
        self.set_status("Démarrage...", MUTED)
        threading.Thread(target=self._download, args=(url, fmt), daemon=True).start()

    def _download(self, url, fmt, from_queue=False):
        try:
            if fmt == FMT_DIRECT or (fmt == FMT_AUTO and is_direct_url(url)):
                ok, msg = self._download_direct(url)
            else:
                ok, msg = self._download_ytdlp(url, fmt)
                if ok is False and fmt == FMT_AUTO and not self.cancel_flag:
                    self.log("Aucune vidéo détectée, essai en téléchargement direct...")
                    ok, msg = self._download_direct(url)
            if from_queue and from_queue is True:
                done_item = None
                for it in list(self.active_downloads):
                    if it["url"] == url:
                        done_item = it
                        self.active_downloads.remove(it)
                        break
                if done_item is not None:
                    self.add_history(msg.strip("✅ Téléchargé : ")
                                     .strip("✅ Fichier enregistré : ")
                                     or done_item["title"], done_item["url"],
                                     done_item["fmt"])
            self._finish(ok, msg)
            if from_queue:
                # passe au suivant après un court délai (laisse l'UI respirer)
                self.root.after(800, self._run_queue)
        except Exception as e:
            if self.cancel_flag:
                self._finish(None, "Téléchargement annulé.")
            else:
                self._finish(False, f"Erreur : {e}")
            if from_queue:
                for it in list(self.active_downloads):
                    if it["url"] == url:
                        self.active_downloads.remove(it)
                        break
                self.root.after(800, self._run_queue)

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
        pro = self.pro_active()
        if is_playlist_url(url) and not pro:
            self.log("Playlist détectée : la version gratuite télécharge le 1er élément. "
                     "Passez à Pro pour toute la playlist.")
        if not pro:
            self.log("Version gratuite : 5 Mo/s max, 1080p max. "
                     "Passez à Pro pour la vitesse illimitée et la 4K.")
        opts = build_ytdlp_opts(fmt, self.download_dir, ffmpeg_path, self._hook,
                                pro=pro, url=url)
        if pro:
            opts["concurrent_fragment_downloads"] = 8  # accélération Pro
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
        except yt_dlp.utils.DownloadCancelled:
            return None, "Téléchargement annulé."
        except Exception as e:
            if self.cancel_flag:
                return None, "Téléchargement annulé."
            msg = str(e)
            self.log(f"Essai initial échoué ({msg[:80]}…) : réessais automatiques.")
            # Stratégies de contournement testées (clients yt-dlp qui passent
            # l'anti-bot de YouTube sans cookies) puis cookies navigateur.
            strategies = []
            if "403" in msg or "forbidden" in msg.lower() or "not a bot" in msg \
                    or "format is not available" in msg.lower():
                strategies = [({"extractor_args": {"youtube": {"player_client": ["android_vr"]}}},
                               "client Android VR"),
                              ({"extractor_args": {"youtube": {"player_client": ["tv_embedded"]}}},
                               "client TV"),
                              ({"extractor_args": {"youtube": {"player_client": ["web_embedded"]}}},
                               "client Web embarqué")]
            if "not a bot" in msg or "cookies" in msg.lower() or strategies:
                strategies += [({"cookiesfrombrowser": (b,)}, f"cookies {b.title()}")
                               for b in ("chrome", "edge", "firefox", "brave", "opera")]
            for extra, label in strategies:
                retry = dict(opts)
                retry.pop("cookiefile", None)
                retry.update(extra)
                try:
                    with yt_dlp.YoutubeDL(retry) as ydl:
                        info = ydl.extract_info(url, download=True)
                    self.log(f"✅ Réussi via {label}.")
                    break
                except yt_dlp.utils.DownloadCancelled:
                    return None, "Téléchargement annulé."
                except Exception:
                    continue
            else:
                if "not a bot" in msg or "cookies" in msg.lower():
                    return False, (
                        "Téléchargement impossible : YouTube demande une vérification.\n\n"
                        "Solutions :\n"
                        "1. Ouvrez youtube.com dans Chrome et connectez-vous à votre compte, "
                        "puis réessayez.\n"
                        "2. Ou mettez yt-dlp à jour (la nouvelle version contourne souvent "
                        "ce blocage).")
                return False, f"Téléchargement impossible : {e}"
        title = (info or {}).get("title", "fichier")
        # yt-dlp connaît le chemin final du fichier
        try:
            final = (info or {}).get("requested_downloads") or []
            if final and final[0].get("filepath"):
                self._last_path = final[0]["filepath"]
        except Exception:
            pass
        return True, f"✅ Téléchargé : {title}"

    def _download_direct(self, url):
        # Sécurité : validation anti-SSRF avant toute requête (CDC §9)
        if HAS_MODULES:
            try:
                url = validate_url(url)
            except SecurityError as e:
                return False, f"🛑 Lien refusé par la sécurité : {e}"
            # Espace disque (CDC §4)
            try:
                usage = shutil.disk_usage(self.download_dir)
                if usage.free < 200 * 1024 * 1024:  # < 200 Mo libres
                    return False, ("🛑 Espace disque insuffisant : "
                                   f"{usage.free/1e9:.2f} Go libres "
                                   "(200 Mo minimum requis).")
            except Exception:
                pass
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
                # Classement automatique : Vidéos / Musique / Images…
                sub = category_for(filename)
                target_dir = os.path.join(self.download_dir, sub) if sub else self.download_dir
                os.makedirs(target_dir, exist_ok=True)
                path = os.path.join(target_dir, filename)
                base, ext = os.path.splitext(path)
                i = 1
                while os.path.exists(path):
                    path = f"{base}({i}){ext}"
                    i += 1
                done = 0
                part = path + ".part"
                # Reprise : si un .part existe et que le serveur supporte Range
                if os.path.exists(part) and total:
                    already = os.path.getsize(part)
                    if 0 < already < total:
                        self.log(f"Reprise à {already/1e6:.1f} Mo...")
                        rh = dict(headers)
                        rh["Range"] = f"bytes={already}-"
                        try:
                            with requests.get(url, headers=rh, stream=True,
                                              timeout=30) as r2:
                                if r2.status_code == 206:
                                    with open(part, "ab") as fh:
                                        for chunk in r2.iter_content(chunk_size=65536):
                                            if self.cancel_flag:
                                                raise InterruptedError
                                            fh.write(chunk)
                                            done = already + (
                                                fh.tell() if hasattr(fh, 'tell') else 0)
                                os.replace(part, path)
                                self.set_progress(100)
                                return True, (f"✅ Fichier enregistré (reprise) : "
                                              f"{os.path.basename(path)}")
                        except Exception:
                            pass  # on repart de zéro plus bas
                with open(part, "wb") as fh:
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
                os.replace(part, path)
                self._last_path = path
                if HAS_MODULES:  # Automation Studio (CDC §6)
                    try:
                        auto.run_rules({
                            "path": path, "title": filename,
                            "notify": notify_windows, "log": lambda m: self.log(m),
                        })
                    except Exception:
                        pass
        except InterruptedError:
            return None, "Téléchargement annulé (reprise possible)."
        except Exception as e:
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
    # v3.0 : l'interface PRINCIPALE est la nouvelle plateforme (9 pages).
    # L'interface classique reste accessible : Parametres -> 'Ouvrir
    # l'interface classique'.
    try:
        from ui.shell import Shell
        from ui.app3 import App3
        root.withdraw()            # pas d'affichage de la fenetre classique
        shell = Shell()
        app = App3(shell)
        shell._app3 = app
        shell.show_page("Accueil")
        shell.mainloop()
    except Exception:
        # repli robuste : si les modules v3 manquent, interface classique
        root.deiconify()
        JohnsonDownload(root)
        root.mainloop()


if __name__ == "__main__":
    main()


# ============================================================
# Recherche réutilisable pour l'interface 3.0 (additif, v2.x intact)
# ============================================================

def search_media(query, source="Tout (toutes plateformes)", page=0):
    """Recherche de médias via le moteur 2.x, sans UI.
    Retourne (results, err). results : liste de dicts
    {title, channel, duration, kind, url, thumb}."""
    if not HAS_YTDLP:
        return [], "yt-dlp manquant."
    prefix = SEARCH_SOURCES.get(source, "ytsearch")
    per_source = SEARCH_COUNT
    want = (page + 1) * per_source
    opts = {"quiet": True, "no_warnings": True, "extract_flat": True,
            "skip_download": True}
    try:
        import yt_dlp as _ytdlp
        with _ytdlp.YoutubeDL(opts) as ydl:
            if prefix == "all":
                import concurrent.futures

                def fetch(key):
                    try:
                        sub = ydl.extract_info(
                            f"{key[:-2]}{want}:{query}", download=False)
                        return (sub or {}).get("entries") or []
                    except Exception:
                        return []

                with concurrent.futures.ThreadPoolExecutor(
                        max_workers=len(SEARCH_ALL_SOURCES)) as ex:
                    groups = list(ex.map(fetch, SEARCH_ALL_SOURCES))
                entries = []
                for i in range(max((len(g) for g in groups), default=0)):
                    for g in groups:
                        if i < len(g):
                            entries.append(g[i])
            else:
                info = ydl.extract_info(
                    f"{prefix}{want}:{query}", download=False)
                entries = (info or {}).get("entries") or []
                if prefix != "all":
                    entries = entries[page * per_source:want]
        results = []
        for e in entries:
            if not e:
                continue
            url = e.get("webpage_url") or e.get("url") or ""
            ie = e.get("ie_key") or e.get("extractor") or ""
            if not url.startswith("http") and e.get("id") and "youtube" in str(ie).lower():
                url = "https://www.youtube.com/watch?v=" + e["id"]
            if not url.startswith("http"):
                continue
            dur = e.get("duration")
            thumb = e.get("thumbnail") or ""
            eid = e.get("id") or ""
            if not thumb and eid and "youtube" in str(ie).lower():
                thumb = f"https://i.ytimg.com/vi/{eid}/mqdefault.jpg"
            elif not thumb and "soundcloud" in str(ie).lower():
                thumb = e.get("artwork_url") or ""
            results.append({
                "title": (e.get("title") or "").strip() or "(sans titre)",
                "channel": e.get("channel") or e.get("uploader") or "",
                "duration": format_duration(dur) if dur else "",
                "kind": ("Vidéo YouTube" if "youtube" in str(ie).lower()
                         else "Audio"),
                "url": url,
                "thumb": thumb,
            })
        return results, None
    except Exception as e:
        return [], str(e)
