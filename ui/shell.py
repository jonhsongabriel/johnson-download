# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — ui/shell.py
Le « shell » : fenêtre avec sidebar FIXE à gauche et zone de contenu à droite.
Seul le contenu change (pages empilées + tkraise), la sidebar ne se reconstruit
jamais — conforme à la maquette et à la demande du développeur.
"""
import tkinter as tk
from ui import theme3 as T


class Shell(tk.Tk):
    """Fenêtre principale v3.0 : sidebar fixe + conteneur de pages."""

    def __init__(self):
        super().__init__()
        self.title("Johnson Download 3.0")
        self.geometry("1180x760")
        self.minsize(980, 620)
        self.configure(bg=T.BG)

        # --- Sidebar (créée UNE seule fois, jamais détruite)
        self.sidebar = tk.Frame(self, bg=T.NAVY, width=248)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # --- Zone de contenu : conteneur unique, pages empilées dedans
        self.content = tk.Frame(self, bg=T.BG)
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {}          # nom -> Frame (créées par register_page)
        self.page_builders = {}  # nom -> fonction qui remplit la page
        self.nav_buttons = {}
        self.current_page = None

    # ------------------------------------------------------------------ sidebar
    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=T.NAVY)
        brand.pack(fill="x", padx=10, pady=(18, 22))
        mark = tk.Label(brand, text="J", bg=T.WHITE, fg=T.NAVY,
                        font=(T.FONT, 17, "bold"), width=3, height=1)
        mark.pack(side="left")
        txt = tk.Frame(brand, bg=T.NAVY)
        txt.pack(side="left", padx=(10, 0))
        tk.Label(txt, text="Johnson Download", bg=T.NAVY, fg=T.WHITE,
                 font=(T.FONT, 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(txt, text="Version 3.0", bg=T.NAVY, fg="#b9d7f1",
                 font=(T.FONT, 9), anchor="w").pack(fill="x")

        groups = [
            ("Espace principal", ["Accueil", "Téléchargements"]),
            ("Découvrir", ["Applications", "Développement", "Espace étudiant"]),
            ("Suivi", ["Mises à jour", "Guides", "Historique"]),
            ("Préférences", ["Paramètres"]),
        ]
        self.nav_buttons = {}
        for label, names in groups:
            tk.Label(self.sidebar, text=label.upper(), bg=T.NAVY, fg="#9fc4e6",
                     font=(T.FONT, 8, "bold"), anchor="w",
                     padx=12).pack(fill="x", pady=(10, 3))
            for name in names:
                b = tk.Button(
                    self.sidebar, text=f" {T.ICONS[name]}  {name}",
                    bg=T.NAVY, fg="#dceafa", activebackground=T.NAVY_HOVER,
                    activeforeground=T.WHITE, relief="flat", bd=0,
                    font=(T.FONT, 10), cursor="hand2", anchor="w", padx=12,
                    pady=8,
                    command=lambda n=name: self.show_page(n))
                b.pack(fill="x", padx=8, pady=1)
                b.bind("<Enter>", lambda e, bb=b: bb["bg"] != T.NAVY_HOVER
                       and bb.config(bg=T.NAVY_HOVER))
                b.bind("<Leave>", lambda e, bb=b, n=name:
                       bb.config(bg=T.NAVY_HOVER if n == self.current_page
                                 else T.NAVY))
                self.nav_buttons[name] = b

        tk.Label(self.sidebar, text="Simple · Pratique · Accessible",
                 bg=T.NAVY, fg="#a9c8e4", font=(T.FONT, 8),
                 pady=10).pack(side="bottom", fill="x")

    # ------------------------------------------------------------------ pages
    def register_page(self, name, builder):
        """Enregistre une page. `builder(page_frame)` est appelé au 1er affichage
        uniquement (construction paresseuse : démarrage rapide)."""
        self.page_builders[name] = builder

    def show_page(self, name):
        """Affiche une page sans toucher à la sidebar ni aux autres pages."""
        if name not in self.page_builders:
            return
        if name not in self.pages:
            frame = tk.Frame(self.content, bg=T.BG)
            frame.place(x=0, y=0, relwidth=1, relheight=1)
            self.page_builders[name](frame)
            self.pages[name] = frame
        self.pages[name].tkraise()
        prev = self.current_page
        self.current_page = name
        # état visuel de la navigation (survol corrigé aussi)
        for n, b in self.nav_buttons.items():
            b.config(bg=T.NAVY_HOVER if n == name else T.NAVY)
        if hasattr(self, "crumb"):
            self.crumb.config(text=name)
