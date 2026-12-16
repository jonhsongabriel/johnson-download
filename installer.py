# -*- coding: utf-8 -*-
"""
Johnson Download — Installateur graphique
Aucune fenêtre CMD : tout se passe dans cette interface.
Étapes : message de bienvenue -> options à cocher -> installation -> terminé.
"""

import os
import sys
import shutil
import threading
import tkinter as tk
from tkinter import ttk, messagebox

APP_NAME = "Johnson Download"
APP_VERSION = "2.1.0"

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

INSTALL_DEFAULT = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
                               "Programs", "Johnson Download")


def app_dir():
    """Dossier contenant l'installateur (là où se trouve l'app compilée)."""
    return (os.path.dirname(os.path.abspath(sys.argv[0]))
            if getattr(sys, "frozen", False)
            else os.path.dirname(os.path.abspath(__file__)))


class Installer:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Installation de {APP_NAME}")
        self.root.geometry("620x480")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        try:
            self.root.iconbitmap(os.path.join(BASE_DIR, "assets", "johnson.ico"))
        except tk.TclError:
            pass

        self.install_dir = tk.StringVar(value=INSTALL_DEFAULT)
        self.var_desktop = tk.BooleanVar(value=True)
        self.var_startmenu = tk.BooleanVar(value=True)
        self.var_autostart = tk.BooleanVar(value=False)
        self.var_run_after = tk.BooleanVar(value=True)

        self.step = 0
        self._build_ui()

    # ------------------------------------------------------------ UI
    def _label(self, parent, text, size=10, bold=False, color=TEXT, **kw):
        return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"), **kw)

    def _btn(self, parent, text, command, bg=CARD, fg=TEXT, hover=ACCENT_HOVER,
             padx=18, pady=8):
        b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                      activebackground=hover, activeforeground="white", bd=0, highlightthickness=0,
                      cursor="hand2", font=("Segoe UI", 10, "bold"),
                      padx=padx, pady=pady)
        b.bind("<Enter>", lambda e: b["state"] == "normal" and b.config(bg=hover))
        b.bind("<Leave>", lambda e: b["state"] == "normal" and b.config(bg=bg))
        return b

    def _build_ui(self):
        header = tk.Frame(self.root, bg=CARD)
        header.pack(fill="x")
        self._label(header, f"⚙️  Installation de {APP_NAME}", 15, True, ACCENT
                    ).pack(anchor="w", padx=20, pady=12)
        self._label(header, f"Version {APP_VERSION} — Aucune fenêtre système ne s'ouvrira.",
                    9, color=MUTED).pack(anchor="w", padx=20, pady=(0, 12))

        self.body = tk.Frame(self.root, bg=BG)
        self.body.pack(fill="both", expand=True, padx=20, pady=14)

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=20, pady=(0, 16))
        self.back_btn = self._btn(footer, "◀ Retour", self.go_back, padx=12, pady=6)
        self.back_btn.pack(side="left")
        self.next_btn = self._btn(footer, "Suivant ▶", self.go_next,
                                  bg=ACCENT, fg="white", padx=26, pady=8)
        self.next_btn.pack(side="right")
        self.step_label = self._label(footer, "Étape 1 / 3", 9, color=MUTED)
        self.step_label.pack(side="right", padx=14)

        self.show_welcome()

    # ---- Étape 1 : bienvenue
    def show_welcome(self):
        self.step = 0
        self._clear(self.body)
        self._label(self.body, "👋 Bienvenue !", 18, True, ACCENT).pack(anchor="w", pady=(10, 6))
        self._label(self.body,
                    f"{APP_NAME} va être installé sur votre ordinateur.\n\n"
                    "✅  Téléchargeur universel : vidéos, MP3, images, documents, APK…\n"
                    "✅  Navigateur intégré : cherchez et téléchargez sans quitter l'app\n"
                    "✅  Recherche avec vignettes (images) des vidéos\n"
                    "✅  Gratuit, sans publicité, code source ouvert\n\n"
                    "Cliquez sur « Suivant » pour choisir vos options.",
                    11, justify="left", anchor="w").pack(anchor="w")
        self.step_label.config(text="Étape 1 / 3")
        self.back_btn.config(state="disabled")

    # ---- Étape 2 : options (cases à cocher)
    def show_options(self):
        self.step = 1
        self._clear(self.body)
        self._label(self.body, "🔧 Options d'installation", 16, True, ACCENT
                    ).pack(anchor="w", pady=(10, 10))
        self._label(self.body, "Cochez ce que vous souhaitez, puis cliquez sur « Installer ».",
                    10, color=MUTED, anchor="w").pack(anchor="w", pady=(0, 14))

        # Dossier d'installation
        folder = tk.Frame(self.body, bg=CARD)
        folder.pack(fill="x", pady=(0, 14))
        self._label(folder, "📁 Dossier d'installation :", 10, True
                    ).pack(anchor="w", padx=14, pady=(10, 4))
        row = tk.Frame(folder, bg=CARD)
        row.pack(fill="x", padx=14, pady=(0, 10))
        e = tk.Entry(row, textvariable=self.install_dir, bg=CARD, fg=TEXT,
                     font=("Segoe UI", 10), relief="flat",
                     highlightthickness=1, highlightcolor=ACCENT)
        e.pack(side="left", fill="x", expand=True, ipady=6)
        self._btn(row, "Parcourir…", self.browse, padx=10, pady=4).pack(side="left", padx=(8, 0))

        # Cases à cocher
        self._checkbox(self.body, "🖥️  Créer un raccourci sur le Bureau",
                       self.var_desktop)
        self._checkbox(self.body, "📁  Ajouter au menu Démarrer",
                       self.var_startmenu)
        self._checkbox(self.body, "🚀  Lancer Johnson Download au démarrage de Windows",
                       self.var_autostart)
        self._checkbox(self.body, "▶️  Lancer l'application quand l'installation est terminée",
                       self.var_run_after)

        self.step_label.config(text="Étape 2 / 3")
        self.back_btn.config(state="normal")
        self.next_btn.config(text="✅  Installer")

    def _checkbox(self, parent, text, var):
        tk.Checkbutton(parent, text=text, variable=var, bg=BG, fg=TEXT,
                       selectcolor=CARD, activebackground=BG, activeforeground=TEXT,
                       font=("Segoe UI", 11), anchor="w", bd=0,
                       highlightthickness=0).pack(fill="x", pady=5)

    def browse(self):
        from tkinter import filedialog
        d = filedialog.askdirectory(initialdir=os.path.dirname(self.install_dir.get()))
        if d:
            self.install_dir.set(os.path.join(d, "Johnson Download"))

    # ---- Étape 3 : progression puis terminé
    def show_progress(self):
        self.step = 2
        self._clear(self.body)
        self._label(self.body, "⏳ Installation en cours…", 16, True, ACCENT
                    ).pack(anchor="w", pady=(10, 10))
        self.status = self._label(self.body, "Préparation…", 10, color=MUTED, anchor="w")
        self.status.pack(anchor="w")
        bar = ttk.Progressbar(self.body, mode="indeterminate")
        bar.pack(fill="x", pady=14)
        bar.start(14)
        self.back_btn.config(state="disabled")
        self.next_btn.config(state="disabled", text="Installation…")
        self.step_label.config(text="Étape 3 / 3")
        threading.Thread(target=self._do_install, daemon=True).start()

    def show_done(self, ok, err=None):
        self._clear(self.body)
        if ok:
            self._label(self.body, "🎉 Installation terminée !", 18, True, GREEN
                        ).pack(anchor="w", pady=(10, 6))
            self._label(self.body,
                        f"{APP_NAME} est installé dans :\n{self.install_dir.get()}\n\n"
                        "Vous pouvez le lancer depuis le Bureau ou le menu Démarrer.",
                        10, color=MUTED, justify="left", anchor="w").pack(anchor="w")
            self.next_btn.config(text="Terminer", state="normal")
            self.next_btn.config(command=self.close)
        else:
            self._label(self.body, "❌ Installation impossible", 16, True, RED
                        ).pack(anchor="w", pady=(10, 6))
            self._label(self.body, str(err), 10, color=MUTED, justify="left",
                        anchor="w").pack(anchor="w")
            self.next_btn.config(text="Fermer", state="normal")
            self.next_btn.config(command=self.close)

    # ------------------------------------------------------------ Actions
    def go_next(self):
        if self.step == 0:
            self.show_options()
        elif self.step == 1:
            self.show_progress()
        else:
            self.close()

    def go_back(self):
        if self.step == 1:
            self.show_welcome()

    def close(self):
        if self.var_run_after.get() and os.path.isfile(self._exe_path()):
            import subprocess
            subprocess.Popen([self._exe_path()], shell=False)
        self.root.destroy()

    def _exe_path(self):
        return os.path.join(self.install_dir.get(), "Johnson Download.exe")

    def _clear(self, frame):
        for w in frame.winfo_children():
            w.destroy()

    def _log(self, msg):
        self.root.after(0, lambda: self.status.config(text=msg))

    def _do_install(self):
        """Copie les fichiers + crée les raccourcis. Aucune fenêtre CMD."""
        try:
            src = app_dir()
            dest = self.install_dir.get()
            self._log("Copie des fichiers…")
            if os.path.abspath(dest) == os.path.abspath(src):
                raise RuntimeError("Choisissez un dossier d'installation différent "
                                   "du dossier actuel.")
            os.makedirs(dest, exist_ok=True)

            exe_src = os.path.join(src, "Johnson Download.exe")
            if not os.path.isfile(exe_src):
                raise RuntimeError(f"« Johnson Download.exe » est introuvable à côté de "
                                   f"cet installateur ({src}). Placez les deux fichiers "
                                   f"dans le même dossier.")
            shutil.copy2(exe_src, self._exe_path())
            self._log("Fichiers copiés ✔")

            # Icône (facultative mais plus jolie)
            for res in ("assets/johnson.ico", "assets/gj-menu-icon.png"):
                p = os.path.join(src, res)
                if os.path.isfile(p):
                    d = os.path.join(dest, res)
                    os.makedirs(os.path.dirname(d), exist_ok=True)
                    shutil.copy2(p, d)

            # Raccourcis (via COM Windows, sans cmd)
            self._log("Création des raccourcis…")
            if self.var_desktop.get():
                self._shortcut(
                    os.path.join(_shell_folder("Desktop"), f"{APP_NAME}.lnk"),
                    self._exe_path(), dest)
            if self.var_startmenu.get():
                menu = _shell_folder("Programs")
                g = os.path.join(menu, APP_NAME)
                os.makedirs(g, exist_ok=True)
                self._shortcut(os.path.join(g, f"{APP_NAME}.lnk"),
                               self._exe_path(), dest)
                self._shortcut(os.path.join(g, f"Désinstaller {APP_NAME}.lnk"),
                               os.path.join(dest, "Uninstall.exe"), dest)

            # Démarrage automatique
            if self.var_autostart.get():
                self._log("Configuration du démarrage automatique…")
                startup = _shell_folder("Startup")
                self._shortcut(os.path.join(startup, f"{APP_NAME}.lnk"),
                               self._exe_path(), dest)

            # Désinstalleur (script Python compilé séparément en Uninstall.exe)
            self._log("Création du désinstalleur…")
            un_src = os.path.join(src, "Uninstall.exe")
            if os.path.isfile(un_src):
                shutil.copy2(un_src, os.path.join(dest, "Uninstall.exe"))

            self.root.after(0, lambda: self.show_done(True))
        except Exception as e:
            self.root.after(0, lambda: self.show_done(False, e))

    def _shortcut(self, lnk_path, target, workdir):
        win32_shortcut().CreateShortcut(lnk_path, target, workdir)


# ---------------------------------------------------------------- Outils Windows
def _shell_folder(name):
    """Renvoie Desktop / Programs / Startup via l'API Windows (pas de cmd)."""
    try:
        import pythoncom
        from win32com.shell import shell, shellcon
        pythoncom.CoInitialize()
        return shell.SHGetSpecialFolderPath(0, getattr(shellcon, f"CSIDL_{name}"))
    except Exception:
        import ctypes.wintypes as wt
        csidl = {"Desktop": 0, "Programs": 2, "Startup": 7}[name]
        buf = wt.MAX_PATH
        import ctypes
        path = ctypes.create_string_buffer(buf)
        ctypes.windll.shell32.SHGetFolderPathA(None, csidl, None, 0, path)
        return path.value.decode(errors="ignore")


class win32_shortcut:
    """Création de raccourcis .lnk via COM, sans fenêtre CMD."""

    def __init__(self):
        try:
            import pythoncom
            from win32com.client import Dispatch
            pythoncom.CoInitialize()
            self._ws = Dispatch("WScript.Shell")
            self._ok = True
        except Exception:
            self._ok = False

    def CreateShortcut(self, lnk, target, workdir):
        if not self._ok:
            # Repli : PowerShell, invisible (pas de fenêtre cmd)
            import subprocess
            cmd = (f"$ws = New-Object -ComObject WScript.Shell; "
                   f"$s = $ws.CreateShortcut('{lnk}'); "
                   f"$s.TargetPath = '{target}'; "
                   f"$s.WorkingDirectory = '{workdir}'; $s.Save()")
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", cmd],
                creationflags=0x08000000)  # CREATE_NO_WINDOW
            return
        s = self._ws.CreateShortCut(lnk)
        s.TargetPath = target
        s.WorkingDirectory = workdir
        s.IconLocation = target
        s.Save()


def main():
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    Installer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
