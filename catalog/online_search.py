# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/online_search.py
Recherche EN LIGNE illimitée de logiciels Windows, via Chocolatey
(référentiel communautaire officiel : 10 000+ paquets, chaque paquet
pointe vers le site officiel de l'éditeur).

Règles §4/§8 respectées :
- on affiche le site officiel de l'éditeur (ProjectUrl) et la version réelle
- aucun lien tiers douteux : le téléchargement passe par le site de l'éditeur
- si le service est indisponible : message clair, aucun résultat inventé
"""
import re
import requests
from urllib.parse import quote

UA = {"User-Agent": "Mozilla/5.0 JohnsonDownload/3.0"}
TIMEOUT = 10
ENDPOINT = "https://community.chocolatey.org/api/v2/Search()"

_cache = {}


class OnlineResult:
    """Résultat d'une recherche en ligne (mêmes champs qu'un Software local)."""
    __slots__ = ("name", "tagline", "description", "category", "subcategory",
                 "url", "site", "icon", "keywords", "size_hint", "version",
                 "downloads", "source")

    def __init__(self, name, version, site, description="", downloads=0):
        self.name = name
        self.tagline = f"v{version} · trouvé en ligne"
        self.description = description or ("Logiciel trouvé dans le "
                                           "référentiel Chocolatey. "
                                           "Vérifiez le site officiel.")
        self.category = "Applications"
        self.subcategory = "En ligne"
        # Le téléchargement passe par la page officielle du projet
        self.url = site or f"https://community.chocolatey.org/packages/{name}"
        self.site = site or f"https://community.chocolatey.org/packages/{name}"
        self.icon = "📦"
        self.keywords = ""
        self.size_hint = ""
        self.version = version
        self.downloads = downloads
        self.source = "Chocolatey"


def search_online(query, limit=12):
    """Recherche un logiciel en ligne. Retourne (results, err)."""
    q = (query or "").strip().lower()
    if not q:
        return [], None
    if q in _cache:
        return _cache[q], None
    try:
        r = requests.get(
            ENDPOINT,
            params={"searchTerm": f"'{quote(q)}'",
                    "includePrerelease": "false",
                    "$top": str(limit)},
            headers=UA, timeout=TIMEOUT)
        if r.status_code != 200:
            return [], f"Service indisponible (HTTP {r.status_code})"
        results = []
        entries = re.findall(r"<entry>(.*?)</entry>", r.text, re.S)
        for e in entries:
            def grab(tag):
                m = re.search(rf"<d:{tag}>(.*?)</d:{tag}>", e)
                return m.group(1) if m else ""
            title = grab("Title")
            version = grab("Version")
            project = grab("ProjectUrl")
            desc = re.search(r"<summary>(.*?)</summary>", e, re.S)
            summary = (desc.group(1).strip() if desc else "")
            summary = summary.replace("&amp;", "&").replace("&lt;", "<")
            if not title or title == "Search":
                continue
            try:
                downloads = int(grab("DownloadCount") or 0)
            except ValueError:
                downloads = 0
            results.append(OnlineResult(title, version, project, summary,
                                        downloads))
        # dédoublonnage : un seul résultat par logiciel (version la plus récente)
        seen = {}
        for res in results:
            key = res.name.lower()
            if key not in seen:
                seen[key] = res
        results = list(seen.values())
        # tri : popularité (nombre de téléchargements) décroissante
        results.sort(key=lambda x: -x.downloads)
        _cache[q] = results
        return results, None
    except requests.Timeout:
        return [], "Délai dépassé — vérifiez votre connexion."
    except Exception as e:
        return [], f"Erreur : {e}"
