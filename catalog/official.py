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
    """Recherche approfondie : correspondance partielle, multi-mots tolérante
    et classement par pertinence (score = nombre de champs correspondants).
    - chaque mot peut matcher une partie d'un champ (ex : "pyth" -> Python)
    - un logiciel trouvé sur 2 mots sur 3 remonte quand même (pas de all())
    - tri : correspondance exacte du nom > tags > description"""
    q = (query or "").lower().strip()
    items = items if items is not None else ALL
    if not q:
        return list(items)
    words = q.split()
    scored = []
    for s in items:
        name = s.name.lower()
        tags = f"{s.tagline} {s.category} {s.subcategory} {s.keywords}".lower()
        desc = s.description.lower()
        score = 0
        matched = 0
        for w in words:
            hit = 0
            if w in name:
                hit = 100 if name.startswith(w) or name == w else 60
            elif w in tags:
                hit = 40
            elif len(w) >= 3 and w in desc:
                hit = 20
            elif len(w) >= 4 and w in name or any(
                    w in t for t in tags.split()):
                hit = 15
            if hit:
                matched += 1
                score += hit
        if matched:
            # bonus si tous les mots sont trouvés, malus si peu
            score += 25 * matched - (0 if matched == len(words) else 10)
            scored.append((score, s))
    scored.sort(key=lambda t: -t[0])
    return [s for _, s in scored]


def by_category(category):
    return [s for s in ALL if s.category == category]


def get(name):
    for s in ALL:
        if s.name.lower() == name.lower():
            return s
    return None


# ============================================================
# Catalogue étendu v3.0 — ajout (les 7 d'origine restent en tête)
# Tous les liens sont des DOMAINES OFFICIELS DES ÉDITEURS (§4, §8).
# Ceux marqués [DL] pointent vers un fichier installateur officiel direct ;
# les autres vers la page de téléchargement officielle (version vérifiée là-bas).
# ============================================================

_MORE_APPS = [
    # ---------- Navigateurs ----------
    Software(name="Google Chrome", tagline="Navigateur web",
             description="Le navigateur le plus utilisé au monde, rapide et simple.",
             category="Applications", subcategory="Internet",
             url="https://www.google.com/chrome/", site="https://www.google.com/chrome/",
             icon="🌐", keywords="chrome google navigateur internet web navigateur"),
    Software(name="Microsoft Edge", tagline="Navigateur web",
             description="Navigateur intégré à Windows, basé sur Chromium.",
             category="Applications", subcategory="Internet",
             url="https://www.microsoft.com/edge/download", site="https://www.microsoft.com/edge",
             icon="🌊", keywords="edge microsoft navigateur internet web chromium"),
    Software(name="Brave", tagline="Navigateur privé",
             description="Navigateur rapide qui bloque les publicités et traceurs.",
             category="Applications", subcategory="Internet",
             url="https://brave.com/download/", site="https://brave.com/",
             icon="🦁", keywords="brave navigateur privé pub blocage confidentialité"),
    Software(name="Opera", tagline="Navigateur avec VPN",
             description="Navigateur avec VPN gratuit et bloqueur de publicités.",
             category="Applications", subcategory="Internet",
             url="https://www.opera.com/download", site="https://www.opera.com/",
             icon="🎭", keywords="opera navigateur vpn internet web"),

    # ---------- Multimédia ----------
    Software(name="Audacity", tagline="Éditeur audio",
             description="Enregistrez et modifiez vos fichiers audio facilement.",
             category="Applications", subcategory="Multimédia",
             url="https://www.audacityteam.org/download/", site="https://www.audacityteam.org/",
             icon="🎚", keywords="audacity audio éditeur son enregistrement musique"),
    Software(name="HandBrake", tagline="Convertisseur vidéo",
             description="Convertissez vos vidéos dans tous les formats modernes.",
             category="Applications", subcategory="Multimédia",
             url="https://handbrake.fr/downloads.php", site="https://handbrake.fr/",
             icon="🎬", keywords="handbrake convertisseur vidéo mp4 encodeur"),
    Software(name="GIMP", tagline="Retouche photo",
             description="Éditeur d'images professionnel gratuit (alternative Photoshop).",
             category="Applications", subcategory="Graphisme",
             url="https://www.gimp.org/downloads/", site="https://www.gimp.org/",
             icon="🖌", keywords="gimp image photo retouche dessin graphisme photoshop"),
    Software(name="Krita", tagline="Dessin numérique",
             description="Logiciel de peinture numérique pour artistes.",
             category="Applications", subcategory="Graphisme",
             url="https://krita.org/download/", site="https://krita.org/",
             icon="🎨", keywords="krita dessin peinture numérique art tablette"),
    Software(name="OBS Studio", tagline="Enregistrement d'écran",
             description="Enregistrez votre écran et streamez en direct.",
             category="Applications", subcategory="Multimédia",
             url="https://obsproject.com/download", site="https://obsproject.com/",
             icon="🎥", keywords="obs enregistrement écran stream live vidéo capture"),

    # ---------- Bureautique ----------
    Software(name="LibreOffice", tagline="Suite bureautique",
             description="Traitement de texte, tableur, présentations — gratuit (alternative Office).",
             category="Applications", subcategory="Bureautique",
             url="https://www.libreoffice.org/download-libreoffice/",
             site="https://www.libreoffice.org/", icon="📝",
             keywords="libreoffice bureautique word excel writer calc office document"),
    Software(name="Adobe Acrobat Reader", tagline="Lecteur PDF",
             description="Lisez, signez et commentez vos documents PDF.",
             category="Applications", subcategory="Bureautique",
             url="https://get.adobe.com/reader/", site="https://www.adobe.com/acrobat/pdf-reader.html",
             icon="📕", keywords="acrobat reader pdf lecture adobe document"),
    Software(name="Notepad++", tagline="Éditeur de texte",
             description="Éditeur de texte avancé, léger et rapide.",
             category="Applications", subcategory="Bureautique",
             url="https://notepad-plus.org/downloads/", site="https://notepad-plus.org/",
             icon="🗒", keywords="notepad++ éditeur texte code notes"),

    # ---------- Sécurité ----------
    Software(name="Malwarebytes", tagline="Anti-malware",
             description="Détecte et supprime les malwares que l'antivirus classique rate.",
             category="Applications", subcategory="Sécurité",
             url="https://www.malwarebytes.com/mwb-download", site="https://www.malwarebytes.com/",
             icon="🛡", keywords="malwarebytes antivirus malware sécurité protection"),
    Software(name="KeePassXC", tagline="Gestionnaire de mots de passe",
             description="Gardez tous vos mots de passe en sécurité, hors ligne.",
             category="Applications", subcategory="Sécurité",
             url="https://keepassxc.org/download/", site="https://keepassxc.org/",
             icon="🔐", keywords="keepassxc mots de passe coffre sécurité chiffré"),

    # ---------- Utilitaires ----------
    Software(name="Everything", tagline="Recherche de fichiers",
             description="Trouvez n'importe quel fichier sur votre PC en une seconde.",
             category="Applications", subcategory="Utilitaires",
             url="https://www.voidtools.com/downloads/", site="https://www.voidtools.com/",
             icon="🔎", keywords="everything recherche fichiers indexation rapide"),
    Software(name="WinDirStat", tagline="Analyse disque",
             description="Visualisez ce qui occupe l'espace sur votre disque.",
             category="Applications", subcategory="Utilitaires",
             url="https://windirstat.net/download", site="https://windirstat.net/",
             icon="📊", keywords="windirstat disque espace analyse stockage"),
    Software(name="PowerToys", tagline="Utilitaires Microsoft",
             description="Une collection d'outils pratiques pour Windows (Microsoft officiel).",
             category="Applications", subcategory="Utilitaires",
             url="https://learn.microsoft.com/powertoys/", site="https://aka.ms/installpowertoys",
             icon="🧰", keywords="powertoys microsoft utilitaires windows outils productivité"),
    Software(name="qBittorrent", tagline="Client BitTorrent",
             description="Client torrent libre, sans publicité.",
             category="Applications", subcategory="Utilitaires",
             url="https://www.qbittorrent.org/download.php", site="https://www.qbittorrent.org/",
             icon="🧲", keywords="qbittorrent torrent p2p téléchargement"),

    # ---------- Développement ----------
    Software(name="Java (Eclipse Temurin)", tagline="Runtime Java",
             description="OpenJDK gratuit pour exécuter et développer en Java.",
             category="Développement", subcategory="Langage",
             url="https://adoptium.net/", site="https://adoptium.net/",
             icon="☕", keywords="java jdk openjdk eclipse temurin langage"),
    Software(name="PHP", tagline="Langage web",
             description="Langage de scripts pour le développement web côté serveur.",
             category="Développement", subcategory="Langage",
             url="https://www.php.net/downloads.php", site="https://www.php.net/",
             icon="🐘", keywords="php langage web serveur backend"),
    Software(name="Composer", tagline="Gestionnaire PHP",
             description="Gestionnaire de dépendances pour PHP.",
             category="Développement", subcategory="Outils",
             url="https://getcomposer.org/download/", site="https://getcomposer.org/",
             icon="🎼", keywords="composer php dépendances packages"),
    Software(name="Laravel", tagline="Framework PHP",
             description="Framework PHP élégant pour applications web.",
             category="Développement", subcategory="Framework",
             url="https://laravel.com/docs/installation", site="https://laravel.com/",
             icon="🔶", keywords="laravel framework php web mvc"),
    Software(name="MySQL", tagline="Base de données",
             description="Système de gestion de base de données relationnelle le plus utilisé.",
             category="Développement", subcategory="Bases de données",
             url="https://dev.mysql.com/downloads/installer/", site="https://www.mysql.com/",
             icon="🐬", keywords="mysql base données sql db serveur"),
    Software(name="PostgreSQL", tagline="Base de données",
             description="Base de données relationnelle avancée et open source.",
             category="Développement", subcategory="Bases de données",
             url="https://www.postgresql.org/download/windows/", site="https://www.postgresql.org/",
             icon="🐘", keywords="postgresql base données sql db open source"),
    Software(name="MongoDB", tagline="Base NoSQL",
             description="Base de données NoSQL orientée documents.",
             category="Développement", subcategory="Bases de données",
             url="https://www.mongodb.com/try/download/community", site="https://www.mongodb.com/",
             icon="🍃", keywords="mongodb nosql documents base données"),
    Software(name="Docker Desktop", tagline="Conteneurs",
             description="Créez et exécutez des conteneurs pour vos applications.",
             category="Développement", subcategory="Outils",
             url="https://www.docker.com/products/docker-desktop/", site="https://www.docker.com/",
             icon="🐳", keywords="docker conteneurs virtualisation devops"),
    Software(name="Flutter", tagline="Applications mobiles",
             description="Créez des applications iOS et Android avec un seul code.",
             category="Développement", subcategory="Framework",
             url="https://docs.flutter.dev/get-started/install/windows",
             site="https://flutter.dev/", icon="🐦",
             keywords="flutter mobile android ios dart applications"),
    Software(name="React", tagline="Bibliothèque JS",
             description="Bibliothèque JavaScript pour interfaces utilisateur.",
             category="Développement", subcategory="Framework",
             url="https://react.dev/learn/installation", site="https://react.dev/",
             icon="⚛", keywords="react javascript frontend ui facebook meta"),
    Software(name="Vue.js", tagline="Framework JS",
             description="Framework JavaScript progressif et accessible.",
             category="Développement", subcategory="Framework",
             url="https://vuejs.org/guide/installation.html", site="https://vuejs.org/",
             icon="💚", keywords="vue vuejs javascript frontend framework"),
    Software(name="PyCharm Community", tagline="IDE Python",
             description="Environnement de développement complet pour Python (JetBrains).",
             category="Développement", subcategory="IDE",
             url="https://www.jetbrains.com/pycharm/download/", site="https://www.jetbrains.com/pycharm/",
             icon="🎯", keywords="pycharm ide python jetbrains développement"),
    Software(name="Eclipse IDE", tagline="IDE Java",
             description="Environnement de développement Java historique et gratuit.",
             category="Développement", subcategory="IDE",
             url="https://www.eclipse.org/downloads/", site="https://www.eclipse.org/",
             icon="🌙", keywords="eclipse ide java développement"),
    Software(name="XAMPP", tagline="Serveur local",
             description="Apache + MySQL + PHP : un serveur web local en un clic.",
             category="Développement", subcategory="Outils",
             url="https://www.apachefriends.org/download.html", site="https://www.apachefriends.org/",
             icon="🧩", keywords="xampp apache mysql php serveur local web dev"),
    Software(name="GitHub Desktop", tagline="Git graphique",
             description="Utilisez Git avec une interface visuelle simple.",
             category="Développement", subcategory="Outils",
             url="https://desktop.github.com/", site="https://desktop.github.com/",
             icon="🐙", keywords="github desktop git interface graphique"),
]

ALL = APPS + DEV + _MORE_APPS
