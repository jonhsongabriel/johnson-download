# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/packs.py
Packs étudiants : des ensembles de logiciels du catalogue officiel.
Un pack ne contient QUE des logiciels déjà présents dans catalog/official.py
(aucun lien nouveau, aucune info inventée — règle §8).
"""
from catalog import official

PACKS = [
    {
        "name": "Pack Étudiant informatique",
        "icon": "💻",
        "description": "L'essentiel pour suivre des cours d'informatique : "
                       "éditeur de code, langage de programmation et outils.",
        "items": ["Visual Studio Code", "Python", "Git"],
    },
    {
        "name": "Pack Développeur Web",
        "icon": "🌐",
        "description": "Pour créer des sites et applications web de A à Z.",
        "items": ["Visual Studio Code", "Node.js", "Git", "Mozilla Firefox"],
    },
    {
        "name": "Pack Bureautique",
        "icon": "📝",
        "description": "Documents, compression et lecture multimédia.",
        "items": ["7-Zip", "VLC media player", "Mozilla Firefox"],
    },
    {
        "name": "Pack Débutant en informatique",
        "icon": "🌱",
        "description": "Les premiers outils à installer sur un ordinateur Windows.",
        "items": ["Mozilla Firefox", "VLC media player", "7-Zip"],
    },
]


def pack_items(pack):
    """Renvoie les objets Software du pack (ignore un nom absent du catalogue)."""
    out = []
    for name in pack["items"]:
        s = official.get(name)
        if s:
            out.append(s)
    return out


def total_size_hint(pack):
    """Somme indicative des tailles connues (texte, jamais faux : '≈' si partiel)."""
    known = [s.size_hint for s in pack_items(pack) if s.size_hint]
    return f"{len(known)} tailles connues" if known else ""
