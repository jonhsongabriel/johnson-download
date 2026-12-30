# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/theme3.py
Charte graphique issue de la maquette validée (mockup3/index.html) :
bleu foncé #003366, bleu #0877c9, fonds clairs lisibles.
Aucune logique ici : uniquement les couleurs, polices et constantes.
"""
# Couleurs de la charte (maquette §5)
NAVY = "#003366"      # barre latérale
NAVY_HOVER = "#145184"  # survol navigation
BLUE = "#0877c9"      # accent principal (boutons, liens)
SKY = "#eaf5ff"       # fonds très clairs
INK = "#172b43"       # texte principal
MUTED = "#718096"     # texte secondaire
LINE = "#e3ebf3"      # bordures
BG = "#f5f8fc"        # fond général
WHITE = "#ffffff"
GREEN = "#15966a"     # statut "Connecté" / succès
RED = "#c0392b"       # erreurs
AMBER = "#b7791f"     # "À vérifier"

FONT = "Segoe UI"

# Icônes de navigation (identiques à la maquette)
ICONS = {
    "Accueil": "⌂",
    "Téléchargements": "⇩",
    "Applications": "▣",
    "Développement": "⌘",
    "Espace étudiant": "▤",
    "Mises à jour": "⟳",
    "Guides": "▧",
    "Historique": "◷",
    "Paramètres": "⚙",
}

NAV_ORDER = list(ICONS.keys())

# Espacements communs (même rythme sur toutes les pages)
PAD = 30          # marge gauche/droite des pages
GAP = 14          # espace entre deux cartes
CARD_PAD = 18     # marge intérieure d'une carte
