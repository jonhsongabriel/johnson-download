# -*- coding: utf-8 -*-
"""Test automatique : ouvre chaque page v3.0, vérifie qu'aucune erreur, capture l'accueil."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui.shell import Shell
from ui.app3 import App3

shell = Shell()
app = App3(shell)
shell._app3 = app
shell.show_page("Accueil")

results = []

def visit(name):
    try:
        shell.show_page(name)
        shell.update_idletasks()
        shell.update()
        ok = shell.current_page == name
        results.append((name, "OK" if ok else "PAS AFFICHEE"))
    except Exception as e:
        results.append((name, f"ERREUR: {e}"))

for page in ["Téléchargements", "Applications", "Développement",
             "Espace étudiant", "Mises à jour", "Guides", "Historique",
             "Paramètres", "Accueil"]:
    visit(page)

# capture de l'accueil
try:
    shell.show_page("Accueil")
    shell.update()
    shell.after(600, lambda: (_snap(shell)))
    def _snap(sh):
        try:
            from PIL import ImageGrab
            x, y = sh.winfo_rootx(), sh.winfo_rooty()
            w, h = sh.winfo_width(), sh.winfo_height()
            img = ImageGrab.grab((x, y, x + w, y + h))
            img.save(r"build\capture_v3_accueil.png")
            print("CAPTURE OK")
        except Exception as e:
            print("capture echec:", e)
    shell.update()
    shell.after(1200, lambda: (_snap(shell), shell.destroy()))
    shell.mainloop()
except Exception:
    pass

for name, status in results:
    print(f"{name}: {status}")
print("BILAN:", sum(1 for _, s in results if s == "OK"), "/", len(results), "pages OK")
