<div align="center">

<img src="assets/gj-menu-icon.png" width="120" alt="Logo Johnson Download"/>

# ⚡ Johnson Download

**Téléchargeur universel pour Windows** — Vidéos • MP3 • Images • Texte • Documents • Archives

Collez un lien, cliquez, c'est téléchargé. 🚀

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows11&logoColor=white)](https://github.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Executable](https://img.shields.io/badge/Download-.exe%20pr%C3%AAt%20%C3%A0%20l'emploi-success)](../../releases)

</div>

---

## 📖 Sommaire

- [À propos](#-à-propos)
- [Fonctionnalités](#-fonctionnalités)
- [Captures d'écran](#-captures-décran)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Sites compatibles](#-sites-compatibles)
- [Structure du projet](#-structure-du-projet)
- [Compilation depuis les sources](#-compilation-depuis-les-sources)
- [Dépannage](#-dépannage)
- [Contribuer](#-contribuer)
- [Licence](#-licence)

---

## 💡 À propos

**Johnson Download** est une application de bureau Windows 100 % gratuite et open-source qui permet
de télécharger **tous types de contenus** à partir d'un simple lien copié :

| Type de contenu | Méthode | Sortie |
|---|---|---|
| 🎬 Vidéos en ligne (YouTube, TikTok, etc.) | Moteur `yt-dlp` | `.mp4` |
| 🎵 Musique / podcasts | Extraction audio `yt-dlp` + FFmpeg | `.mp3` |
| 🖼️ Images (liens directs) | Téléchargement HTTP | `.png`, `.jpg`, `.webp`… |
| 📄 Documents | Téléchargement HTTP | `.pdf`, `.txt`, `.docx`… |
| 📦 Archives / logiciels | Téléchargement HTTP | `.zip`, `.exe`, `.apk`… |

### 🌐 Nouveau : Navigateur intégré

L'application contient désormais un **navigateur web intégré** (onglet « Navigateur intégré ») :
- 🔍 **Barre de recherche** : tapez une recherche Google ou une URL directement dans l'app
- ⚡ **Accès rapide** : Google, YouTube, Facebook, TikTok, X en un clic
- 🧭 Boutons **Précédent / Suivant / Actualiser** comme un vrai navigateur
- ⬇️ **Bouton « Télécharger cette page »** : envoie automatiquement l'URL courante vers le module de téléchargement — plus besoin de copier/coller !

L'application est livrée avec **FFmpeg intégré** : aucun logiciel supplémentaire à installer.

---

## ✨ Fonctionnalités

- ✅ **Détection automatique** du type de lien (vidéo, audio, fichier direct)
- ✅ **🌐 Navigateur intégré** : cherchez sur Google/Facebook/TikTok directement dans l'app, puis téléchargez sans copier-coller
- ✅ **Bouton « Coller »** — récupère le lien directement depuis votre presse-papiers
- ✅ **Barre de progression en temps réel** avec vitesse de téléchargement
- ✅ **Choix de la qualité vidéo** : 720p, 1080p ou meilleure disponible
- ✅ **Conversion MP3** intégrée (192 kbps)
- ✅ **Choix du dossier de destination**
- ✅ **Bouton Annuler** pendant le téléchargement
- ✅ **Journal d'activité** détaillé
- ✅ **Aucun écrasement de fichier** — incrémentation automatique `(1)`, `(2)`…
- ✅ **Portable** : copiez l'exe où vous voulez, même sur clé USB
- ✅ **Aucune publicité, aucun compte, aucune collecte de données**

---

## 🖼️ Captures d'écran

<div align="center">

Interface principale — sombre, moderne et simple :

```
┌────────────────────────────────────────────────────────────┐
│  🦝  ⚡ Johnson Download                                    │
│      Vidéos • MP3 • Images • Texte • Tout type de fichier  │
│                                                            │
│  ┌──────────────────────────────────────────┐ ┌──────────┐ │
│  │  Collez votre lien ici...                │ │ 📋 Coller│ │
│  └──────────────────────────────────────────┘ └──────────┘ │
│                                                            │
│  Format : [ Détection automatique ▼ ]   📂 Dossier...      │
│  📁 Destination : C:\Users\...\Johnson Download            │
│                                                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                 ⬇️  TÉLÉCHARGER                       │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                    ✋ Annuler                          │  │
│  └──────────────────────────────────────────────────────┘  │
│  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░  63%                          │
│  Téléchargement... 24.5 / 38.9 Mo (4.2 MiB/s)              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Journal : Lien vidéo détecté...                       │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
```

</div>

---

## 📥 Installation

### Option 1 — Exécutable prêt à l'emploi (recommandé ✅)

1. Allez dans la section **[Releases](../../releases)** de ce dépôt
2. Téléchargez **`Johnson Download.exe`**
3. Double-cliquez — c'est tout ! *(aucune installation, aucun Python requis)*
4. *(Optionnel)* Créez un raccourci sur le Bureau pour y accéder en un clic

> 💡 Si Windows SmartScreen affiche un avertissement, cliquez sur
> **« Informations complémentaires »** → **« Exécuter quand même »**
> (normal pour les applications open-source sans certificat payant).

### Option 2 — Depuis les sources (développeurs)

```bash
# 1. Cloner le dépôt
git clone https://github.com/VOTRE-NOM/johnson-download.git
cd johnson-download

# 2. Installer les dépendances
pip install requests yt-dlp pillow

# 3. Lancer l'application
python johnson_download.py
```

**Prérequis** : [Python 3.8+](https://www.python.org/downloads/)
*(FFmpeg est optionnel en développement ; téléchargez-le si vous voulez la conversion MP3.)*

---

## 🚀 Utilisation

1. **Copiez** un lien (Ctrl+C) — depuis YouTube, TikTok, un site d'image, un site de téléchargement…
2. Ouvrez **Johnson Download** et cliquez sur **📋 Coller** *(ou collez manuellement)*
3. Choisissez le **format** :

   | Format | Usage |
   |---|---|
   | Détection automatique | L'app choisit toute seule 👍 |
   | Vidéo (meilleure qualité) | Meilleure résolution disponible |
   | MP3 (audio seulement) | Musique, podcasts |
   | Vidéo 1080p / 720p | Qualité spécifique |
   | Fichier direct | Images, PDF, zip, apk… |

4. Cliquez sur **⬇️ TÉLÉCHARGER**
5. Votre fichier est enregistré dans **`Téléchargements\Johnson Download`**
   *(ou dans le dossier choisi via 📂 Dossier…)*

### 💨 Astuces

- ⌨️ **Entrée** dans le champ de lien = démarrer le téléchargement directement
- 📁 Les fichiers existants ne sont jamais écrasés : `video(1).mp4`, `video(2).mp4`…
- ✋ **Annuler** supprime le fichier incomplet et libère votre connexion
- 📝 Le **journal** en bas affiche chaque étape du téléchargement

---

## 🌐 Sites compatibles

La détection des vidéos utilise **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**, qui prend en charge
**des milliers de sites** :

YouTube • TikTok • Instagram • Facebook • Twitter/X • Vimeo • Dailymotion • Twitch •
SoundCloud • Reddit • Pinterest • Bilibili • et [beaucoup d'autres](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)

Pour les liens **directs** (se terminant par `.jpg`, `.mp3`, `.pdf`, `.zip`…), **n'importe quel site** fonctionne.

> ⚠️ **Avertissement légal** : téléchargez uniquement du contenu dont vous possédez les droits
> ou qui est autorisé au téléchargement. Johnson Download n'est pas affilié aux plateformes citées.

---

## 📂 Structure du projet

```
johnson-download/
├── johnson_download.py      # Code source principal (Python + Tkinter + navigateur intégré)
├── assets/
│   ├── gj-menu-icon.png     # Logo de l'application
│   └── johnson.ico          # Icône Windows (générée depuis le logo)
├── ffmpeg_bin/
│   └── ffmpeg.exe           # FFmpeg (conversion MP3 / fusion vidéo)
├── Johnson Download.bat     # Lanceur alternatif (via Python)
├── README.md                # Ce fichier
├── LICENSE                  # Licence MIT
├── CONTRIBUTING.md          # Guide de contribution
└── .gitignore               # Fichiers exclus du dépôt
```

---

## 🔨 Compilation depuis les sources

Pour générer votre propre `.exe` autonome :

```bash
# 1. Installer PyInstaller
pip install pyinstaller

# 2. Compiler (icône + logo + FFmpeg inclus)
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name "Johnson Download" ^
    --icon "assets\johnson.ico" ^
    --add-data "assets;assets" ^
    --add-binary "ffmpeg_bin\ffmpeg.exe;." ^
    johnson_download.py

# 3. L'exécutable est dans dist\Johnson Download.exe
```

---

## 🛠️ Dépannage

| Problème | Solution |
|---|---|
| « yt-dlp manquant » | `pip install yt-dlp` |
| Erreur SmartScreen | *Informations complémentaires* → *Exécuter quand même* |
| La vidéo ne se télécharge pas | Mettez à jour : `pip install -U yt-dlp` (YouTube change souvent) |
| MP3 impossible en mode sources | Téléchargez [FFmpeg](https://www.gyan.dev/ffmpeg/builds/) et placez `ffmpeg.exe` à côté du script |
| L'antivirus signale l'exe | Faux positif courant avec PyInstaller ; vérifiez sur [VirusTotal](https://www.virustotal.com/) |
| Le lien ne fonctionne pas | Essayez le format « Fichier direct » si le lien finit par une extension |

---

## 🤝 Contribuer

Les contributions sont les bienvenues ! Consultez [CONTRIBUTING.md](CONTRIBUTING.md).

1. Forkez le projet 🍴
2. Créez une branche : `git checkout -b ma-fonctionnalite`
3. Commitez : `git commit -m "Ajout de ma fonctionnalité"`
4. Poussez : `git push origin ma-fonctionnalite`
5. Ouvrez une **Pull Request** ✅

---

## ⭐ Soutenir le projet

Si Johnson Download vous est utile :

- ⭐ **Laissez une étoile** sur le dépôt — c'est gratuit et ça aide énormément !
- 🐛 **Signalez les bugs** via les [Issues](../../issues)
- 💬 **Partagez-le** à vos amis

---

## 💖 Soutenir le projet

Johnson Download est **100 % gratuit** et le restera. Mais le développement,
les tests et la maintenance prennent du temps. Si l'application vous est utile,
votre soutien fait toute la différence : 🙏

<div align="center">

### ☕ Offrez-moi un café

[![Donate PayPal](https://img.shields.io/badge/💵_Donate-PayPal-00457C?logo=paypal&logoColor=white&style=for-the-badge)](https://www.paypal.com/donate/?business=jonhsonratsimbaherison@gmail.com)
[![Mobile Money](https://img.shields.io/badge/📱_Mobile_Money-MVola%20%7C%20Orange%20%7C%20Airtel-orange?style=for-the-badge)](#-mobile-money-madagascar)
[![Sponsor GitHub](https://img.shields.io/badge/❤️_Sponsor-GitHub_Sponsors-EA4AAA?logo=github&logoColor=white&style=for-the-badge)](https://github.com/sponsors/jonhsongabriel)

</div>

### 📱 Mobile Money (Madagascar)

Vous êtes à Madagascar ? Vous pouvez soutenir le projet directement par Mobile Money :

| Opérateur | Numéro | Nom du bénéficiaire |
|---|---|---|
| 🟡 **MVola** (Telma) | `034 00 000 00` | RATSIMBAHERISON Jonhson |
| 🟠 **Orange Money** | `032 00 000 00` | RATSIMBAHERISON Jonhson |
| 🔴 **Airtel Money** | `033 00 000 00` | RATSIMBAHERISON Jonhson |

> ⚠️ **Remplacez les numéros ci-dessus par vos vrais numéros** — ils sont là à titre d'exemple.
>
> 📲 **Comment faire** : `#111#` (MVola) ou l'app de votre opérateur →
> *Transfert d'argent* → entrez le numéro → montant → confirmez.
> Puis envoyez une capture à **jonhsonratsimbaherison@gmail.com** pour être remercié ici !

> 🔒 Votre numéro Mobile Money reste privé : il apparaît uniquement dans ce README
> public, jamais partagé avec des tiers.

⭐ Laissez une étoile au dépôt &nbsp;•&nbsp; 🐛 [Signalez un bug](../../issues/new) &nbsp;•&nbsp; 🔀 Proposez une amélioration &nbsp;•&nbsp; 📢 Parlez-en autour de vous

</div>

> 💡 Votre don finance : les nouveaux formats, la correction des bugs quand
> YouTube change son site, les futures mises à jour… Merci ! ❤️

<div align="center">

**Autres moyens d'aider (gratuits !)**

⭐ Laissez une étoile au dépôt &nbsp;•&nbsp; 🐛 [Signalez un bug](../../issues/new) &nbsp;•&nbsp; 🔀 Proposez une amélioration &nbsp;•&nbsp; 📢 Parlez-en autour de vous

</div>

---

## 📄 Licence

Distribué sous licence **MIT**. Voir [LICENSE](LICENSE) pour plus de détails.

<div align="center">

**Fait avec ❤️ par [Jonhson](https://github.com/jonhsongabriel)**

*Johnson Download — Téléchargez tout, simplement.* ⚡

</div>
