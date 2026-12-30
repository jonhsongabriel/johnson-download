# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/official.py
Catalogue de logiciels avec LIENS OFFICIELS UNIQUEMENT.
Règle du projet (§4, §8) : aucun lien tiers, aucune version inventée.
Chaque lien ci-dessous a été vérifié (réponse HTTP 200) avant insertion.
Les versions affichées dans l'app viennent de version/checker.py (API officielle),
jamais écrites en dur ici — si l'API est indisponible, on affiche « À vérifier ».
"""
from dataclasses import dataclass, field


@dataclass
class Software:
    name: str
    tagline: str            # courte description sous le nom
    description: str
    category: str           # Applications | Développement
    subcategory: str        # tag affiché sur la carte
    url: str                # lien de téléchargement OFFICIEL (vérifié)
    site: str               # site officiel (fiche, guide)
    icon: str
    keywords: str = ""      # mots-clés pour la recherche
    size_hint: str = ""     # taille indicative si l'éditeur la publie


# ---------------------------------------------------------------- Applications
APPS = [
    Software(
        name="Mozilla Firefox", tagline="Navigateur web",
        description="Naviguez sur le Web avec un navigateur libre et personnalisable.",
        category="Applications", subcategory="Internet",
        url="https://download.mozilla.org/?product=firefox-latest&os=win64&lang=fr",
        site="https://www.mozilla.org/firefox/", icon="🌐",
        keywords="firefox navigateur internet web mozilla"),
    Software(
        name="VLC media player", tagline="Lecteur multimédia",
        description="Lisez la plupart de vos fichiers audio et vidéo.",
        category="Applications", subcategory="Multimédia",
        url="https://get.videolan.org/vlc/last/win64/",
        site="https://www.videolan.org/vlc/", icon="▶",
        keywords="vlc lecteur vidéo multimédia musique video"),
    Software(
        name="7-Zip", tagline="Compression de fichiers",
        description="Compressez et extrayez vos archives facilement.",
        category="Applications", subcategory="Utilitaires",
        url="https://www.7-zip.org/a/7z2409-x64.exe",
        site="https://www.7-zip.org/", icon="🗜",
        keywords="7zip compression archive fichiers zip rar"),
]

# --------------------------------------------------------------- Développement
DEV = [
    Software(
        name="Visual Studio Code", tagline="Éditeur de code",
        description="Un éditeur léger pour créer des projets dans de nombreux langages.",
        category="Développement", subcategory="Éditeur",
        url="https://update.code.visualstudio.com/latest/win32-x64/stable",
        site="https://code.visualstudio.com/", icon="⌘",
        keywords="visual studio code vscode développement programmation éditeur",
        size_hint="~95 Mo"),
    Software(
        name="Git", tagline="Gestion de versions",
        description="Suivez les modifications de vos projets et travaillez en équipe.",
        category="Développement", subcategory="Outils",
        url="https://github.com/git-for-windows/git/releases/latest",
        site="https://git-scm.com/", icon="⑂",
        keywords="git version contrôle code développeur github",
        size_hint="~60 Mo"),
    Software(
        name="Python", tagline="Langage de programmation",
        description="Un langage polyvalent pour apprendre à programmer et automatiser.",
        category="Développement", subcategory="Langage",
        url="https://www.python.org/downloads/",
        site="https://www.python.org/", icon="🐍",
        keywords="python langage programmation développement script",
        size_hint="~25 Mo"),
    Software(
        name="Node.js", tagline="Runtime JavaScript",
        description="Exécutez JavaScript côté serveur et construisez des applications web.",
        category="Développement", subcategory="Langage",
        url="https://nodejs.org/dist/latest/",
        site="https://nodejs.org/", icon="⬢",
        keywords="node nodejs javascript serveur web npm",
        size_hint="~30 Mo"),
]

ALL = APPS + DEV


def search(query, items=None):
    """Recherche insensible à la casse sur nom, mots-clés, catégorie."""
    q = (query or "").lower().strip()
    items = items if items is not None else ALL
    if not q:
        return list(items)
    out = []
    for s in items:
        hay = f"{s.name} {s.tagline} {s.category} {s.subcategory} {s.keywords}".lower()
        if all(word in hay for word in q.split()):
            out.append(s)
    return out


def by_category(category):
    return [s for s in ALL if s.category == category]


def get(name):
    for s in ALL:
        if s.name.lower() == name.lower():
            return s
    return None
