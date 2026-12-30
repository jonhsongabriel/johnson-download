# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/media_results.py
Liste de résultats de recherche (cartes avec miniature 16:9), partagée par la
page Accueil et l'onglet Recherche : une seule logique, un seul rendu.
"""
import tkinter as tk

from ui import theme3 as T
from ui.widgets import ResponsiveGrid, media_card


class MediaResults:
    def __init__(self, shell, parent, on_download, on_view, loader, min_col=460):
        self.shell = shell
        self.on_download = on_download
        self.on_view = on_view
        self.loader = loader
        self.widget = tk.Frame(parent, bg=T.BG)
        self.grid = ResponsiveGrid(self.widget, min_col, max_cols=3)

    def clear(self):
        self.grid.set_items([])
        for w in self.widget.winfo_children():
            w.destroy()

    def show(self, results):
        self.clear()
        cards = [media_card(self.widget, r, self.on_download, self.on_view,
                            self.loader) for r in results]
        self.grid.set_items(cards)
