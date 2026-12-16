# -*- coding: utf-8 -*-
"""Johnson Download — Désinstalleur graphique (aucune fenêtre CMD)."""

import os
import sys
import shutil
import tkinter as tk
from tkinter import messagebox

APP_NAME = "Johnson Download"
BG = "#0f1220"
CARD = "#1b1f33"
ACCENT = "#4f7cff"
RED = "#ff6b6b"
GREEN = "#2ecc71"
TEXT = "#e8ebff"
MUTED = "#8a90b0"


def shell_folder(csidl):
    import ctypes
    path = ctypes.create_string_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathA(None, csidl, None, 0, path)
    return path.value.decode(errors="ignore")


class Uninstaller:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Désinstaller {APP_NAME}")
        self.root.geometry("480x300")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.dest = os.path.dirname(os.path.abspath(sys.argv[0]))

        tk.Label(root, text=f"🗑️  Désinstaller {APP_NAME}", bg=BG, fg=RED,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(20, 8))
        tk.Label(root, text=("Cette application va être supprimée de :\n" + self.dest +
                             "\n\nLes fichiers téléchargés ne sont PAS touchés."),
                 bg=BG, fg=TEXT, font=("Segoe UI", 10), justify="left"
                 ).pack(anchor="w", padx=22)

        self.var = tk.BooleanVar(value=False)
        tk.Checkbutton(root, text="Supprimer aussi mes raccourcis (Bureau, Démarrage)",
                       variable=self.var, bg=BG, fg=TEXT, selectcolor=CARD,
                       activebackground=BG, activeforeground=TEXT,
                       font=("Segoe UI", 10), bd=0, highlightthickness=0,
                       anchor="w").pack(fill="x", padx=22, pady=(14, 10))

        row = tk.Frame(root, bg=BG)
        row.pack(fill="x", padx=22, pady=(6, 20))
        tk.Button(row, text="Annuler", command=root.destroy, bg=CARD, fg=TEXT,
                  relief="flat", padx=16, pady=8, cursor="hand2",
                  font=("Segoe UI", 10, "bold")).pack(side="right")
        tk.Button(row, text="🗑️  Désinstaller", command=self.run, bg=RED, fg="white",
                  relief="flat", padx=16, pady=8, cursor="hand2",
                  font=("Segoe UI", 10, "bold"),
                  activebackground="#d94f4f").pack(side="right", padx=(0, 10))

    def run(self):
        if not messagebox.askyesno(APP_NAME, "Confirmer la désinstallation ?"):
            return
        try:
            dest = self.dest
            # Supprime les fichiers de l'application
            for name in os.listdir(dest):
                p = os.path.join(dest, name)
                if name.lower() in ("johnson download.exe", "uninstall.exe",
                                    "desinstaller johnson download.lnk"):
                    os.remove(p)
                elif name == "assets":
                    shutil.rmtree(p, ignore_errors=True)

            # Raccourcis
            if self.var.get():
                for csidl, lnk in ((0, f"{APP_NAME}.lnk"), (2, f"{APP_NAME}\\{APP_NAME}.lnk")):
                    base = shell_folder(csidl)
                    p = os.path.join(base, lnk)
                    if os.path.isfile(p):
                        os.remove(p)
                    gp = os.path.dirname(p)
                    if gp.endswith(APP_NAME) and os.path.isdir(gp):
                        shutil.rmtree(gp, ignore_errors=True)

            messagebox.showinfo(APP_NAME, "✅ Désinstallation terminée.\nMerci d'avoir utilisé l'application !")
            self.root.destroy()
        except Exception as e:
            messagebox.showerror(APP_NAME, f"Erreur : {e}")


def main():
    root = tk.Tk()
    Uninstaller(root)
    root.mainloop()


if __name__ == "__main__":
    main()
