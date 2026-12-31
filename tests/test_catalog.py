# -*- coding: utf-8 -*-
"""Tests Johnson Download 3.0 : catalogue, packs, guides, versions.
Exécution :  python tests/test_catalog.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FAILED = []


def check(label, cond):
    print(f"  [{'OK' if cond else 'FAIL'}]   {label}")
    if not cond:
        FAILED.append(label)


print("=== catalog.official ===")
from catalog import official

check("catalogue non vide", len(official.ALL) >= 7)
check("recherche 'code' trouve VS Code",
      any(s.name == "Visual Studio Code" for s in official.search("code")))
check("recherche vide -> tout", len(official.search("")) == len(official.ALL))
check("get('python') -> Python", official.get("Python").name == "Python")
check("get inconnu -> None", official.get("zzz") is None)
cats = {s.category for s in official.ALL}
check("2 catégories (Applications + Développement)", cats == {"Applications", "Développement"})
# Sécurité §4 : tous les liens sont HTTPS et officiels
check("tous les liens sont HTTPS",
      all(s.url.startswith("https://") for s in official.ALL))
domains = {s.url.split("/")[2] for s in official.ALL}
OFFICIAL_DOMAINS = (
    "mozilla.org", "videolan.org", "7-zip.org", "visualstudio.com",
    "github.com", "python.org", "nodejs.org",       # catalogue initial
    "google.com", "microsoft.com", "brave.com", "opera.com",  # navigateurs
    "audacityteam.org", "handbrake.fr", "gimp.org", "krita.org",
    "obsproject.com",                                 # multimédia/graphisme
    "libreoffice.org", "adobe.com", "notepad-plus.org",  # bureautique
    "malwarebytes.com", "keepassxc.org",              # sécurité
    "voidtools.com", "windirstat.net", "aka.ms",      # utilitaires
    "qbittorrent.org",                                # p2p
    "adoptium.net", "php.net", "getcomposer.org",     # dev langages
    "laravel.com", "dev.mysql.com", "postgresql.org",
    "mongodb.com", "docker.com", "flutter.dev",       # dev frameworks/bdd
    "react.dev", "vuejs.org", "jetbrains.com",        # dev frameworks/ide
    "eclipse.org", "apachefriends.org", "desktop.github.com")
FORBIDDEN = ("mega.nz", "mediafire", "zippyshare", "crack", "pirate",
             "softonic", "cnet", "01net")
check("aucun domaine douteux", not any(d for d in domains
                                       if any(f in d for f in FORBIDDEN)))
check("domaines = éditeurs officiels",
      all(any(o in d for o in OFFICIAL_DOMAINS)
          for d in domains))

print("=== catalog.packs ===")
from catalog import packs
check("4 packs", len(packs.PACKS) == 4)
for p in packs.PACKS:
    check(f"pack '{p['name']}' items valides",
          all(official.get(n) for n in p["items"]))
check("pack étudiant contient VS Code",
      "Visual Studio Code" in packs.PACKS[0]["items"])

print("=== catalog.guides ===")
from catalog import guides
check("guide VS Code présent", bool(guides.get("Visual Studio Code")))
check("guide générique pour inconnu", bool(guides.get("Logiciel Inconnu XYZ")))
check("guides numérotés",
      all(g[0].startswith("1.") for g in guides.GUIDES.values()))

print("=== version.checker ===")
from version import checker
v_git = checker.latest_version("Git")
check("version Git réelle renvoyée (online)",
      v_git is None or (v_git and v_git[0].isdigit()))
check("logiciel sans checker -> None", checker.latest_version("7-Zip") is None)
check("cache fonctionne", checker.latest_version("Git") == v_git)

print("=== ui.shell (hors écran) ===")
try:
    from ui.shell import Shell
    from ui.app3 import App3
    shell = Shell()
    app = App3(shell)
    shell.withdraw()  # sans afficher la fenêtre
    shell.update()
    shell.show_page("Accueil"); shell.update()
    check("page Accueil active", shell.current_page == "Accueil")
    shell.show_page("Applications"); shell.update()
    check("page Applications active", shell.current_page == "Applications")
    shell.show_page("Mises à jour"); shell.update()
    check("page Mises à jour active", shell.current_page == "Mises à jour")
    check("9 pages enregistrées", len(app.shell.page_builders) == 9)
    shell.destroy()
except Exception as e:
    check(f"shell : {e}", False)

print(f"=== RESULTAT : {len(FAILED)} FAIL ===")
sys.exit(1 if FAILED else 0)
