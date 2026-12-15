# -*- coding: utf-8 -*-
"""
Johnson Download — Téléchargeur universel
Vidéos, MP3, images, texte, et tout type de fichier depuis un lien copié.
"""

import os
import re
import threading
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import requests
except ImportError:
    print("Installez: pip install requests")
    sys.exit(1)

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False

APP_NAME = "Johnson Download"
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "assets", "gj-menu-icon.png")
DEFAULT_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Johnson Download")

APP_DIR = os.path.dirname(os.path.abspath(sys.argv[0])) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))

def find_ffmpeg():
    """Cherche ffmpeg.exe à côté de l'app, dans le bundle, ou dans le PATH."""
    candidates = [
        os.path.join(BASE_DIR, "ffmpeg.exe"),
        os.path.join(APP_DIR, "ffmpeg.exe"),
        os.path.join(APP_DIR, "ffmpeg_bin", "ffmpeg.exe"),
        os.path.join(os.path.dirname(APP_DIR), "ffmpeg_bin", "ffmpeg.exe"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return "ffmpeg"

# Extensions de fichiers directs courants
DIRECT_EXT = (
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico",
    ".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma",
    ".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv",
    ".pdf", ".txt", ".doc", ".docx", ".xls", ".xlsx", ".pptx",
    ".zip", ".rar", ".7z", ".tar", ".gz", ".iso", ".exe", ".apk", ".csv", ".json", ".xml", ".html",
)

VIDEO_SITES = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com",
               "facebook.com", "twitter.com", "x.com", "vimeo.com",
               "dailymotion.com", "twitch.tv", "soundcloud.com")


class JohnsonDownload:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("700x520")
        self.root.minsize(620, 480)
        self.root.configure(bg="#0f1220")
        try:
            self.logo_img = tk.PhotoImage(file=ICON_PATH)
            self.root.iconphoto(True, self.logo_img)
        except tk.TclError:
            self.logo_img = None

        self.download_dir = DEFAULT_DIR
        os.makedirs(self.download_dir, exist_ok=True)
        self.cancel_flag = False

        self._build_styles()
        self._build_ui()

    # ---------------- UI ----------------
    def _build_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Accent.TButton", background="#4f7cff", foreground="white")
        style.map("Accent.TButton", background=[("active", "#3a63d8")])
        style.configure("TCombobox", font=("Segoe UI", 11), padding=6)
        style.configure("Horizontal.TProgressbar", troughcolor="#1b1f33",
                        background="#4f7cff", thickness=14)

    def _build_ui(self):
        f = tk.Frame(self.root, bg="#0f1220")
        f.pack(fill="both", expand=True, padx=18, pady=14)

        # ---- Onglets : Téléchargement / Navigateur intégré ----
        self.notebook = ttk.Notebook(f)
        self.notebook.pack(fill="both", expand=True)

        tab_dl = tk.Frame(self.notebook, bg="#0f1220")
        tab_web = tk.Frame(self.notebook, bg="#0f1220")
        self.notebook.add(tab_dl, text=" ⬇️ Téléchargement ")
        self.notebook.add(tab_web, text=" 🌐 Navigateur intégré ")

        self._build_download_tab(tab_dl)
        try:
            self._build_browser_tab(tab_web)
        except Exception as e:
            tk.Label(tab_web, text=f"Navigateur indisponible : {e}",
                     fg="#8a90b0", bg="#0f1220").pack(pady=20)

    def _build_download_tab(self, f):
        header = tk.Frame(f, bg="#0f1220")
        header.pack(fill="x", pady=(6, 0))
        if self.logo_img is not None:
            try:
                from PIL import Image, ImageTk
                logo = Image.open(ICON_PATH).resize((52, 52), Image.LANCZOS)
                self._logo_tk = ImageTk.PhotoImage(logo)
                tk.Label(header, image=self._logo_tk, bg="#0f1220").pack(side="left", padx=(0, 10))
            except Exception:
                pass
        tk.Label(header, text="⚡ Johnson Download", font=("Segoe UI", 22, "bold"),
                 fg="#4f7cff", bg="#0f1220").pack(side="left")
        tk.Label(f, text="Vidéos • MP3 • Images • Texte • Tout type de fichier",
                 font=("Segoe UI", 10), fg="#8a90b0", bg="#0f1220").pack(anchor="w", pady=(0, 10))

        # ---- Navigateur intégré ----
    def _build_browser_tab(self, tab):
        import tkinterweb

        bar = tk.Frame(tab, bg="#0f1220")
        bar.pack(fill="x", padx=10, pady=8)

        tk.Button(bar, text="◀", command=lambda: self.browser.back(),
                  bg="#1b1f33", fg="white", relief="flat", width=3,
                  font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 4))
        tk.Button(bar, text="▶", command=lambda: self.browser.forward(),
                  bg="#1b1f33", fg="white", relief="flat", width=3,
                  font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 4))
        tk.Button(bar, text="⟳", command=lambda: self.browser.reload(),
                  bg="#1b1f33", fg="white", relief="flat", width=3,
                  font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 4))

        self.web_entry = tk.Entry(bar, font=("Segoe UI", 11), bg="#1b1f33",
                                  fg="white", insertbackground="white",
                                  relief="flat", highlightthickness=1,
                                  highlightbackground="#4f7cff",
                                  highlightcolor="#4f7cff")
        self.web_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=4)
        self.web_entry.bind("<Return>", lambda e: self.web_go())

        tk.Button(bar, text="Aller", command=self.web_go,
                  bg="#4f7cff", fg="white", relief="flat", padx=14,
                  font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 4))
        tk.Button(bar, text="⬇️ Télécharger cette page", command=self.web_download_current,
                  bg="#2ecc71", fg="white", relief="flat", padx=10,
                  font=("Segoe UI", 10, "bold")).pack(side="left")

        # Raccourcis sites populaires
        quick = tk.Frame(tab, bg="#0f1220")
        quick.pack(fill="x", padx=10)
        tk.Label(quick, text="Accès rapide :", font=("Segoe UI", 9),
                 fg="#8a90b0", bg="#0f1220").pack(side="left")
        for name, url in [("Google", "https://www.google.com"),
                          ("YouTube", "https://www.youtube.com"),
                          ("Facebook", "https://www.facebook.com"),
                          ("TikTok", "https://www.tiktok.com"),
                          ("X", "https://x.com")]:
            tk.Button(quick, text=name, bg="#1b1f33", fg="#c8ccf0", relief="flat",
                      padx=8, font=("Segoe UI", 9),
                      command=lambda u=url: self.web_navigate(u)).pack(side="left", padx=3)

        self.browser = tkinterweb.HtmlFrame(tab, messages_enabled=False)
        self.browser.pack(fill="both", expand=True, padx=10, pady=(6, 10))
        self.browser.on_link_click(self._on_web_link)
        self.browser.load_html("<h2 style='font-family:Segoe UI'>🌐 Chargez un site avec la barre ci-dessus.</h2>")

    def web_normalize(self, text):
        text = text.strip()
        if not text:
            return None
        if text.startswith("http://") or text.startswith("https://"):
            return text
        if " " not in text and "." in text:
            return "https://" + text
        return "https://www.google.com/search?q=" + text.replace(" ", "+")

    def web_go(self):
        url = self.web_normalize(self.web_entry.get())
        if url:
            self.web_navigate(url)

    def web_navigate(self, url):
        self.web_entry.delete(0, "end")
        self.web_entry.insert(0, url)
        self.notebook.select(1)
        try:
            self.browser.load_url(url)
        except Exception as e:
            self.log(f"Erreur navigateur : {e}")

    def _on_web_link(self, url):
        # Met à jour la barre d'adresse quand l'utilisateur clique sur un lien
        if url:
            self.web_entry.delete(0, "end")
            self.web_entry.insert(0, url)

    def web_download_current(self):
        url = self.web_entry.get().strip()
        if not url:
            messagebox.showwarning(APP_NAME, "Naviguez d'abord vers une page.")
            return
        self.notebook.select(0)
        self.url_entry.delete(0, "end")
        self.url_entry.insert(0, url)
        self.start_download()

        self.url_frame = tk.Frame(f, bg="#0f1220")
        self.url_frame.pack(fill="x", pady=4)
        self.url_entry = tk.Entry(self.url_frame, font=("Segoe UI", 12), bg="#1b1f33",
                                  fg="white", insertbackground="white",
                                  relief="flat", highlightthickness=1,
                                  highlightbackground="#4f7cff", highlightcolor="#4f7cff")
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=8)
        self.url_entry.insert(0, "")
        self.url_entry.bind("<Return>", lambda e: self.start_download())

        btn_paste = ttk.Button(self.url_frame, text="📋 Coller", command=self.paste_clipboard)
        btn_paste.pack(side="left", padx=(8, 0))

        opt_frame = tk.Frame(f, bg="#0f1220")
        opt_frame.pack(fill="x", pady=10)

        tk.Label(opt_frame, text="Format :", font=("Segoe UI", 10),
                 fg="#8a90b0", bg="#0f1220").pack(side="left")
        self.format_var = tk.StringVar(value="Détection automatique")
        self.format_combo = ttk.Combobox(opt_frame, textvariable=self.format_var, width=28,
                                         values=["Détection automatique", "Vidéo (meilleure qualité)",
                                                 "MP3 (audio seulement)", "Vidéo 1080p", "Vidéo 720p",
                                                 "Fichier direct (image, zip, texte...)"],
                                         state="readonly")
        self.format_combo.pack(side="left", padx=(6, 16))

        tk.Button(opt_frame, text="📂 Dossier...", command=self.choose_dir,
                  bg="#1b1f33", fg="white", relief="flat", padx=10, pady=5,
                  font=("Segoe UI", 9)).pack(side="left")

        self.dir_label = tk.Label(f, text=f"📁 Destination : {self.download_dir}",
                                  font=("Segoe UI", 9), fg="#6a7090", bg="#0f1220", wraplength=660,
                                  justify="left", anchor="w")
        self.dir_label.pack(fill="x")

        self.dl_btn = ttk.Button(f, text="⬇️  TÉLÉCHARGER", style="Accent.TButton",
                                 command=self.start_download)
        self.dl_btn.pack(fill="x", pady=12, ipady=6)

        self.cancel_btn = ttk.Button(f, text="✋ Annuler", command=self.cancel_download,
                                     state="disabled")
        self.cancel_btn.pack(fill="x", pady=(0, 8))

        self.progress = ttk.Progressbar(f, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 4))

        self.status_label = tk.Label(f, text="Prêt. Collez un lien puis cliquez sur Télécharger.",
                                     font=("Segoe UI", 10), fg="#8a90b0", bg="#0f1220",
                                     wraplength=660, justify="left", anchor="w")
        self.status_label.pack(fill="x")

        log_frame = tk.Frame(f, bg="#1b1f33")
        log_frame.pack(fill="both", expand=True, pady=(8, 0))
        self.log_text = tk.Text(log_frame, height=10, bg="#1b1f33", fg="#c8ccf0",
                                relief="flat", font=("Consolas", 9), state="disabled")
        self.log_text.pack(fill="both", expand=True)

    # ---------------- Helpers ----------------
    def log(self, msg):
        def _do():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", msg + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.root.after(0, _do)

    def set_status(self, msg):
        self.root.after(0, lambda: self.status_label.config(text=msg))

    def set_progress(self, pct):
        def _do():
            self.progress["value"] = pct
        self.root.after(0, _do)

    def paste_clipboard(self):
        try:
            text = self.root.clipboard_get().strip()
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, text)
            self.log("Lien collé : " + text)
        except tk.TclError:
            self.log("Presse-papiers vide.")

    def choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.download_dir)
        if d:
            self.download_dir = d
            self.dir_label.config(text=f"📁 Destination : {d}")

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning(APP_NAME, "Collez d'abord un lien.")
            return
        if not (url.startswith("http://") or url.startswith("https://")
                or url.startswith("ftp://")):
            url = "https://" + url
        self.dl_btn.config(state="disabled")
        self.cancel_btn.config(state="normal")
        self.cancel_flag = False
        threading.Thread(target=self._download, args=(url,), daemon=True).start()

    def cancel_download(self):
        self.cancel_flag = True
        self.set_status("Annulation demandée...")
        if HAS_YTDLP:
            yt_dlp.utils.interrupt = True

    def _done(self, ok, msg):
        def _do():
            self.dl_btn.config(state="normal")
            self.cancel_btn.config(state="disabled")
            self.set_status(msg)
            if ok:
                messagebox.showinfo(APP_NAME, msg)
            else:
                messagebox.showerror(APP_NAME, msg)
        self.root.after(0, _do)

    # ---------------- Téléchargement ----------------
    def _download(self, url):
        fmt = self.format_var.get()
        try:
            is_direct = fmt.startswith("Fichier direct")
            if not is_direct and fmt == "Détection automatique":
                ext = os.path.splitext(url.split("?")[0])[1].lower()
                is_direct = any(ext == e for e in DIRECT_EXT) and not any(
                    s in url for s in VIDEO_SITES)

            if is_direct:
                ok, msg = self._download_direct(url)
            else:
                ok, msg = self._download_ytdlp(url, fmt)
            self._done(ok, msg)
        except Exception as e:
            self._done(False, f"Erreur : {e}")

    def _hook(self, d):
        if self.cancel_flag:
            raise yt_dlp.utils.DownloadCancelled()
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes", 0)
            if total:
                self.set_progress(done / total * 100)
                self.set_status(f"Téléchargement... {done/1e6:.1f} / {total/1e6:.1f} Mo "
                                f"({d.get('_speed_str','').strip()})")
        elif d["status"] == "finished":
            self.set_progress(100)
            self.set_status("Finalisation...")

    def _download_ytdlp(self, url, fmt):
        if not HAS_YTDLP:
            return False, "yt-dlp manquant. Lancez : pip install yt-dlp"
        self.log(f"Lien vidéo/streaming détecté : {url}")

        ffmpeg_path = find_ffmpeg()
        if "MP3" in fmt:
            opts = {
                "format": "bestaudio/best",
                "outtmpl": os.path.join(self.download_dir, "%(title)s.%(ext)s"),
                "postprocessors": [{"key": "FFmpegExtractAudio",
                                    "preferredcodec": "mp3",
                                    "preferredquality": "192"}],
                "progress_hooks": [self._hook],
                "quiet": True, "no_warnings": True,
            }
        else:
            if "1080" in fmt:
                f = "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
            elif "720" in fmt:
                f = "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
            else:
                f = "bestvideo+bestaudio/best"
            opts = {
                "format": f,
                "outtmpl": os.path.join(self.download_dir, "%(title)s.%(ext)s"),
                "merge_output_format": "mp4",
                "progress_hooks": [self._hook],
                "quiet": True, "no_warnings": True,
            }
        opts["ffmpeg_location"] = ffmpeg_path
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title", "fichier")
        return True, f"✅ Téléchargé : {title}"

    def _download_direct(self, url):
        self.log(f"Fichier direct détecté : {url}")
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        with requests.get(url, headers=headers, stream=True, timeout=30) as r:
            r.raise_for_status()
            filename = os.path.basename(url.split("?")[0]) or "fichier_telecharge"
            if "Content-Disposition" in r.headers:
                m = re.search(r"filename\*?=(?:UTF-8''|\"?)([^\";]+)", r.headers["Content-Disposition"])
                if m:
                    filename = m.group(1)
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
                        fh.close()
                        os.remove(path)
                        return False, "Téléchargement annulé."
                    fh.write(chunk)
                    done += len(chunk)
                    if total:
                        self.set_progress(done / total * 100)
                        self.set_status(f"Téléchargement... {done/1e6:.1f} / {total/1e6:.1f} Mo")
        self.set_progress(100)
        return True, f"✅ Fichier enregistré : {os.path.basename(path)}"


def main():
    root = tk.Tk()
    JohnsonDownload(root)
    root.mainloop()


if __name__ == "__main__":
    main()
