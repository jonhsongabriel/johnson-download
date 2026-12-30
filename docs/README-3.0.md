# Johnson Download 3.0

**Johnson Download** évolue : au-delà du téléchargement de médias, la version 3.0
devient une **plateforme** qui rassemble téléchargements, logiciels, outils de
développement et ressources pour étudiants — avec un objectif constant :
**simplicité, sécurité et sources officielles uniquement**.

- Site : https://jonhsongabriel.github.io/johnson-download/
- Dépôt : https://github.com/jonhsongabriel/johnson-download
- Plateforme cible : **Windows** (architecture pensée pour Linux/macOS plus tard)

---

## Les 9 sections de la nouvelle interface

| Section | Contenu |
|---|---|
| **Accueil** | Recherche globale (Ctrl+K), statistiques, logiciels populaires |
| **Téléchargements** | Le moteur éprouvé de la v2.x (yt-dlp : vidéos, MP3, playlists, liens directs) |
| **Applications** | Catalogue : navigateurs, multimédia, utilitaires — liens officiels vérifiés |
| **Développement** | VS Code, Git, Python, Node.js… versions réelles via API officielles |
| **Espace étudiant** | Packs prêts à installer : informatique, web, bureautique, débutant |
| **Mises à jour** | Versions de l'app ET du catalogue, consultées en ligne, installation sur confirmation |
| **Guides** | Pas-à-pas d'installation écrits pour un débutant |
| **Historique** | Reprise de l'historique SQLite existant |
| **Paramètres** | Dossier de téléchargement + accès à l'« interface classique » v2.x |

La **barre latérale est fixe** : seules les pages se changent (empilement
`tkraise`, sans reconstruction — conforme à la maquette).

---

## Sécurité (priorité du projet)

- **Liens officiels uniquement** : mozilla.org, videolan.org, 7-zip.org,
  visualstudio.com, github.com (git-for-windows), python.org, nodejs.org.
  Aucun miroir, aucun agrégateur.
- Chaque lien a été **vérifié (HTTP 200)** avant insertion dans le catalogue.
- Passage systématique par `core/security.validate_url` (anti-SSRF du projet).
- **Versions réelles** issues des serveurs des éditeurs (GitHub API,
  python.org, nodejs.org). Si la source est indisponible : « À vérifier » —
  **jamais de version inventée**.
- **Aucune exécution automatique** : l'app télécharge, l'utilisateur ouvre
  l'installateur lui-même. Les guides rappellent les précautions.
- Tests automatisés qui **refusent tout domaine douteux** dans le catalogue
  (`tests/test_catalog.py`).

---

## Architecture

```
johnson_download3.py     # point d'entrée v3.0 (APP_VERSION = 3.0.0)
johnson_download.py      # application 2.x — INTACTE, toujours accessible
ui/
  theme3.py              # charte maquette : #003366, #0877c9, fonds clairs
  shell.py               # fenêtre : sidebar FIXE + pages empilées (tkraise)
  app3.py                # les 9 pages + actions (téléchargement, guides…)
  widgets.py             # cartes, pills, stats, toast
catalog/
  official.py            # fiches logiciels + liens officiels vérifiés
  packs.py               # packs étudiants (composés du catalogue uniquement)
  guides.py              # guides d'installation pas-à-pas
version/
  checker.py             # versions réelles via API officielles (cache inclus)
core/ storage/ automation/   # inchangés (sécurité, SQLite, règles)
```

**Principe** : `johnson_download.py` (2.x) n'a pas été réécrit — la v3.0 est un
module parallèle qui **réutilise** le moteur, la sécurité et le stockage
existants. Retour arrière possible à tout moment (Paramètres → interface
classique).

---

## Tests

```
python tests/test_catalog.py     # 31 vérifications v3.0 (catalogue, sécurité, UI)
python tests/test_core.py        # sécurité réseau, empreintes (17)
python tests/test_automation.py  # règles (7)
python tests/test_phase4.py      # Passport/Timeline/Collections (10)
```

---

## Lancement

```
python johnson_download3.py       # interface 3.0
python johnson_download.py        # interface 2.x (inchangée)
```

---

## Licence et attribution

Voir `LICENSE` et `NOTICE.md`. Johnson Download — RATSIMBAHERISON Jonhson.
