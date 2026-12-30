# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — johnson_download3.py
Point d'entrée de la nouvelle interface (sidebar fixe + pages).
L'application 2.x (johnson_download.py) reste inchangée et toujours
accessible depuis Paramètres → « Ouvrir l'interface classique ».
Lancement :  python johnson_download3.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

APP_VERSION = "3.0.0"

from ui.shell import Shell
from ui.app3 import App3


def main():
    shell = Shell()
    app = App3(shell)
    shell._app3 = app          # accès au contrôleur pour Ctrl+K
    shell.show_page("Accueil")  # page de départ (immédiat, pas différé)

    def _ctrl_k(event):
        shell.show_page("Accueil")
        if getattr(app, "_search_entry", None):
            app._search_entry.focus_set()
    shell.bind_all("<Control-k>", _ctrl_k)
    shell.mainloop()


if __name__ == "__main__":
    main()
