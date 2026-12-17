<div align="center">

<img src="assets/gj-menu-icon.png" width="120" alt="Logo Johnson Download"/>

# ⚡ Johnson Download

**Téléchargeur pour Windows** — Vidéos • MP3 • Images • Documents • Archives

Collez un lien (ou recherchez), cliquez, c'est téléchargé. 🚀

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows11&logoColor=white)](https://github.com/jonhsongabriel/johnson-download)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Télécharger](https://img.shields.io/badge/T%C3%A9l%C3%A9charger-Setup.exe-success)](https://github.com/jonhsongabriel/johnson-download/releases/latest)

</div>

---

## 📖 Sommaire

[À propos](#-à-propos) • [Fonctionnalités](#-fonctionnalités) • [Installation](#-installation) • [Utilisation](#-utilisation) • [Sites compatibles](#-sites-compatibles) • [Compilation](#-compilation-depuis-les-sources) • [Dépannage](#-dépannage) • [Contribuer](#-contribuer) • [Soutenir](#-soutenir-le-projet) • [Licence](#-licence)

---

## 💡 À propos

**Johnson Download** est une application de bureau Windows gratuite et open-source, organisée en **4 onglets** :

| Onglet | Ce que vous faites |
|---|---|
| ⬇️ **Télécharger un lien** | Vous collez un lien, vous choisissez le format, vous cliquez sur *Télécharger maintenant*. Le bouton **🔍 Inspecter** analyse le lien avant de télécharger. |
| 🔍 **Rechercher** | Vous tapez un mot-clé : liste de résultats avec **miniature**, titre, chaîne et durée, pagination, puis téléchargement du résultat choisi. |
| 🕘 **Historique** | Tous vos téléchargements, avec filtre et export CSV. |
| ⚙️ **Automation** | Règles « Quand… alors… » sans programmer (classement, empreinte SHA-256, notification…). |

| Type de contenu | Méthode | Sortie |
|---|---|---|
| 🎬 Vidéos en ligne (YouTube, TikTok, etc.) | Moteur `yt-dlp` | `.mp4` |
| 🎵 Musique / podcasts | `yt-dlp` + FFmpeg | `.mp3` |
| 🖼️ Images, 📄 documents, 📦 archives (liens directs) | Téléchargement HTTP | `.png`, `.pdf`, `.zip`, `.apk`… |

---

## ✨ Fonctionnalités

- ✅ **Coller un lien et télécharger** — détection automatique du type (vidéo, audio, fichier direct)
- ✅ **Recherche intégrée** (« Tout », YouTube, SoundCloud) avec miniatures et pagination
- ✅ **Qualité au choix** : meilleure, 1080p, 720p, ou **MP3 192 kbps**
- ✅ **Reprise automatique** des téléchargements interrompus (fichiers `.part`)
- ✅ **Notifications Windows** à la fin d'un téléchargement
- ✅ **Classement automatique** par dossiers (Vidéos, Musique, Images…)
- ✅ **Historique** avec filtre et **export CSV**
- ✅ **Link Inspector** : domaine, type, taille annoncée, redirections et avertissements avant de télécharger
- ✅ **Download Passport, Timeline et Collections** pour retrouver et organiser vos téléchargements
- ✅ **Automation Studio** : règles Quand/Alors activables et désactivables
- ✅ **Sécurité** : liens vers `localhost` et réseaux privés refusés (anti-SSRF), empreinte **SHA-256**, vérification de l'espace disque
- ✅ Thème clair / sombre, progression en temps réel, bouton **Annuler**
- ✅ Vos données restent **sur votre ordinateur** (`%APPDATA%\JohnsonDownload`)
- ✅ Aucune publicité, aucun compte

---

## 📥 Installation

### ✅ Option 1 — Installateur Windows (recommandé)

1. Ouvrez la page **[Releases](https://github.com/jonhsongabriel/johnson-download/releases/latest)**
2. Téléchargez **`Johnson-Download-Setup.exe`** et double-cliquez dessus
3. L'assistant d'installation s'ouvre (aucune fenêtre noire). **Cochez ou décochez** :
   - ☑ Créer un raccourci sur le **Bureau**
   - ☑ Ajouter au **menu Démarrer**
   - ☐ Lancer au **démarrage de Windows**
   - ☑ **Lancer** Johnson Download à la fin
4. Cliquez sur **Suivant**, puis **Installer**, puis **Terminer**

**Rien d'autre à installer** : Python, FFmpeg et le moteur de téléchargement sont déjà inclus.
Il s'installe pour votre compte seulement (pas besoin d'être administrateur).

> 🛡️ Si Windows affiche « Windows a protégé votre ordinateur » : cliquez sur **Informations
> complémentaires** → **Exécuter quand même**. Le programme n'est pas signé numériquement
> (certificat payant), ce qui est normal pour un logiciel libre.
>
> 🗑️ **Désinstaller** : *Paramètres Windows → Applications → Johnson Download*. Le désinstalleur
> propose de supprimer ou non votre historique. Vos fichiers téléchargés ne sont jamais supprimés.

### Option 2 — Version portable (sans installation)

Téléchargez **`Johnson-Download-Portable.exe`** depuis les Releases et double-cliquez : rien n'est installé.

> 🔐 Le fichier `SHA256.txt` des Releases contient l'empreinte de chaque fichier.
> Vérification dans PowerShell : `Get-FileHash .\Johnson-Download-Setup.exe -Algorithm SHA256`

### Option 3 — Depuis les sources (développeurs)

```bash
git clone https://github.com/jonhsongabriel/johnson-download.git
cd johnson-download
pip install -r requirements.txt
python johnson_download.py
```

**Prérequis** : [Python 3.10+](https://www.python.org/downloads/). Pour la conversion **MP3** et la fusion
vidéo+son en haute qualité, installez [FFmpeg](https://www.gyan.dev/ffmpeg/builds/) (dans le PATH, ou placez
`ffmpeg.exe` dans `ffmpeg_bin/`). Sans FFmpeg, les vidéos sont téléchargées en fichier unique (qualité limitée)
et le MP3 est indisponible.

---

## 🚀 Utilisation

### Télécharger un lien
1. Copiez un lien (Ctrl+C) puis ouvrez l'application — il se colle tout seul *(ou cliquez sur **📋 Coller**)*
2. *(Facultatif)* Cliquez sur **🔍 Inspecter** pour analyser le lien
3. Choisissez le **format**, puis cliquez sur **⬇️ TÉLÉCHARGER MAINTENANT**

### Rechercher
1. Ouvrez l'onglet **🔍 Rechercher**, tapez un mot-clé, choisissez la source, cliquez sur **Rechercher**
2. Sélectionnez un résultat, choisissez *Vidéo* ou *MP3*
3. **Double-clic** (ou bouton vert **⬇️ Télécharger la sélection**)

Les fichiers sont enregistrés dans `Téléchargements\Johnson Download` (ou le dossier choisi avec **📂 Changer**).

---

## 🌐 Sites compatibles

La détection des vidéos utilise **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** :
YouTube • TikTok • Instagram • Facebook • Twitter/X • Vimeo • Dailymotion • Twitch • SoundCloud • Reddit • et
[beaucoup d'autres](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md).
Pour les liens **directs** (`.jpg`, `.mp3`, `.pdf`, `.zip`…), n'importe quel site fonctionne.

> ⚠️ **Avertissement légal** : téléchargez uniquement du contenu dont vous possédez les droits, qui est
> libre de droits, ou dont le téléchargement est autorisé. Chaque utilisateur est responsable de l'usage
> qu'il fait de l'application. Johnson Download n'est affilié à aucune des plateformes citées.

---

## 📂 Structure du projet

```
johnson-download/
├── johnson_download.py        # Application (Python + Tkinter)
├── core/                      # Sécurité (anti-SSRF, SHA-256) et Link Inspector
├── storage/                   # Base SQLite locale (historique, passport, collections)
├── automation/                # Automation Studio (règles Quand/Alors)
├── tests/                     # Tests unitaires
├── installer/
│   └── johnson_download.iss   # Script de l'installateur Windows (Inno Setup)
├── assets/                    # Logo et icône
├── docs/                      # Site de présentation (GitHub Pages)
├── .github/workflows/
│   ├── release.yml            # Compile Setup.exe + exe portable à chaque tag
│   └── ci.yml                 # Vérifie le code et lance les tests à chaque push
├── Johnson Download.bat       # Lanceur direct via Python (développeurs)
└── README.md • LICENSE • CONTRIBUTING.md • RELEASE_NOTES.md
```

---

## 🔨 Compilation depuis les sources

**Automatique (GitHub Actions)** : publiez un tag, GitHub compile l'application, l'installateur
`Johnson-Download-Setup.exe`, la version portable et `SHA256.txt`, puis les ajoute aux Releases.

```bash
git tag v2.8.2
git push --tags
```

**Manuelle** (placez d'abord `ffmpeg.exe` dans `ffmpeg_bin\`) :

```bash
pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --onefile --windowed ^
    --name "Johnson Download" ^
    --icon "assets\johnson.ico" ^
    --add-data "assets;assets" ^
    --add-binary "ffmpeg_bin\ffmpeg.exe;." ^
    johnson_download.py
```

L'exécutable est créé dans `dist\Johnson Download.exe`. Pour fabriquer aussi l'installateur, installez
[Inno Setup 6](https://jrsoftware.org/isdl.php) puis lancez
`ISCC.exe /DAppVersion=2.8.2 installer\johnson_download.iss` (résultat : `dist\Johnson-Download-Setup.exe`).

---

## 🛠️ Dépannage

| Problème | Solution |
|---|---|
| Avertissement SmartScreen | *Informations complémentaires* → *Exécuter quand même* |
| La vidéo ne se télécharge pas | Les sites changent souvent : installez la dernière version depuis les Releases (ou `pip install -U yt-dlp` en mode sources) |
| MP3 impossible en mode sources | Installez FFmpeg (voir Installation, option 3) |
| L'antivirus signale l'exe | Faux positif fréquent avec PyInstaller ; comparez l'empreinte `SHA256.txt` ou compilez vous-même |
| La recherche échoue | Vérifiez votre connexion Internet, puis mettez à jour l'application |
| Un lien est refusé | Les adresses locales et privées (`localhost`, `192.168…`) sont bloquées volontairement |

---

## 🤝 Contribuer

Les contributions sont bienvenues ! Voir [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 💖 Soutenir le projet

Johnson Download est **gratuit** et le restera. Si l'application vous est utile, votre soutien finance
les mises à jour (les sites changent souvent) et les nouvelles fonctions. Merci ! 🙏

<div align="center">

[![Donate PayPal](https://img.shields.io/badge/💵_Don-PayPal-00457C?logo=paypal&logoColor=white&style=for-the-badge)](https://www.paypal.com/donate/?business=jonhsonratsimbaherison@gmail.com)
[![Sponsor GitHub](https://img.shields.io/badge/❤️_Sponsor-GitHub_Sponsors-EA4AAA?logo=github&logoColor=white&style=for-the-badge)](https://github.com/sponsors/jonhsongabriel)

</div>

### 📱 Mobile Money (Madagascar)

| Opérateur | Numéro | Bénéficiaire |
|---|---|---|
| 🟡 **MVola** (Telma) | `034 37 371 79` | RATSIMBAHERISON Jonhson |

**Autres façons d'aider (gratuites)** : ⭐ une étoile sur le dépôt • 🐛 [signaler un bug](https://github.com/jonhsongabriel/johnson-download/issues/new) • 📢 en parler autour de vous.

---

## 📄 Licence

Distribué sous licence **MIT**. Voir [LICENSE](LICENSE).

Johnson Download utilise des programmes tiers distincts : [yt-dlp](https://github.com/yt-dlp/yt-dlp)
(domaine public) et [FFmpeg](https://ffmpeg.org/) (licence GPL, fourni par
[BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)).

<div align="center">

**Fait avec ❤️ par [Jonhson](https://github.com/jonhsongabriel)**

</div>
