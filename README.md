<div align="center">

<img src="assets/gj-menu-icon.png" width="120" alt="Logo Johnson Download"/>

# ⚡ Johnson Download

**Téléchargeur pour Windows** — Vidéos • MP3 • Images • Documents • Archives

Collez un lien (ou recherchez), cliquez, c'est téléchargé. 🚀

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows11&logoColor=white)](https://github.com/jonhsongabriel/johnson-download)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Télécharger](https://img.shields.io/badge/Download-.exe%20pr%C3%AAt%20%C3%A0%20l'emploi-success)](https://github.com/jonhsongabriel/johnson-download/releases/latest)

</div>

---

## 📖 Sommaire

[À propos](#-à-propos) • [Fonctionnalités](#-fonctionnalités) • [Installation](#-installation) • [Utilisation](#-utilisation) • [Sites compatibles](#-sites-compatibles) • [Compilation](#-compilation-depuis-les-sources) • [Dépannage](#-dépannage) • [Contribuer](#-contribuer) • [Soutenir](#-soutenir-le-projet) • [Licence](#-licence)

---

## 💡 À propos

**Johnson Download** est une application de bureau Windows gratuite et open-source.
L'interface tient en **deux onglets** :

| Onglet | Ce que vous faites |
|---|---|
| ⬇️ **Télécharger un lien** | Vous collez un lien, vous choisissez le format, vous cliquez sur *Télécharger*. |
| 🔍 **Rechercher** | Vous tapez un mot-clé (YouTube ou SoundCloud), vous voyez la liste des résultats **avec l'image miniature** (titre, chaîne, durée, vignette), vous téléchargez celui que vous voulez. |

| Type de contenu | Méthode | Sortie |
|---|---|---|
| 🎬 Vidéos en ligne (YouTube, TikTok, etc.) | Moteur `yt-dlp` | `.mp4` |
| 🎵 Musique / podcasts | `yt-dlp` + FFmpeg | `.mp3` |
| 🖼️ Images, 📄 documents, 📦 archives (liens directs) | Téléchargement HTTP | `.png`, `.pdf`, `.zip`, `.apk`… |

---

## ✨ Fonctionnalités

- ✅ **Deux onglets clairs** : coller un lien, ou rechercher et choisir
- ✅ **Vraie recherche intégrée** (YouTube / SoundCloud) avec liste de résultats
- ✅ **Vignettes (images)** affichées dans les résultats de recherche 🖼️
- ✅ **Détection automatique** du type de lien (vidéo, audio, fichier direct)
- ✅ **Lien pré-rempli** automatiquement si vous venez d'en copier un
- ✅ Choix de la qualité : meilleure, 1080p, 720p, ou **MP3 192 kbps**
- ✅ Progression en temps réel, bouton **Annuler**, journal d'activité
- ✅ Choix du **dossier de destination** + bouton « Ouvrir »
- ✅ Les liens directs n'écrasent **jamais** un fichier existant (`fichier(1).pdf`…)
- ✅ Une seule vidéo à la fois (pas de playlist téléchargée par erreur)
- ✅ Portable : copiez l'exe où vous voulez
- ✅ Aucune publicité, aucun compte, aucune collecte de données par l'application

---

## 📥 Installation

### ✅ Option 1 — Assistant d'installation (le plus simple)

1. Téléchargez le projet : bouton vert **Code** → **Download ZIP**, puis **dézippez-le**
   *(clic droit → Extraire tout)*
2. Double-cliquez sur **`Installer Johnson Download`**
3. Une **fenêtre d'installation** s'ouvre (aucune fenêtre noire). **Cochez ou décochez** ce que vous voulez :
   - ☑ Créer un raccourci sur le **Bureau**
   - ☑ Ajouter au **menu Démarrer**
   - ☑ Installer **FFmpeg** (pour le MP3 et la meilleure qualité vidéo)
   - ☑ **Lancer** Johnson Download à la fin
4. Cliquez sur **Installer**, attendez la fin, puis sur **Terminer**.

> 🐍 Python est nécessaire au fonctionnement : si votre ordinateur n'en a pas, l'assistant l'installe
> automatiquement (case « Python » cochée et verrouillée).
>
> 🛡️ Si Windows affiche un avertissement de sécurité (« Windows a protégé votre ordinateur », ou
> « Ouvrir le fichier — Avertissement de sécurité ») : cliquez sur **Informations complémentaires** →
> **Exécuter quand même** / **Ouvrir**. Les fichiers d'installation sont des scripts lisibles avec le Bloc-notes.
> Certains antivirus se méfient des scripts : l'option 2 (`.exe`) évite ce souci.
>
> 🗑️ **Désinstaller** : *Paramètres Windows → Applications → Johnson Download*, ou `Desinstaller.vbs`
> dans `%LOCALAPPDATA%\Johnson Download` (vos fichiers téléchargés sont conservés).

### Option 2 — Exécutable `.exe` (aucun Python requis)

1. Ouvrez la page **[Releases](https://github.com/jonhsongabriel/johnson-download/releases/latest)**
2. Téléchargez **`Johnson Download.exe`** (FFmpeg est inclus) et double-cliquez dessus
3. *(Optionnel)* Clic droit → **Envoyer vers → Bureau (créer un raccourci)**

> 🔐 Le fichier `SHA256.txt` de la Release contient l'empreinte de l'exe
> (`Get-FileHash "Johnson Download.exe" -Algorithm SHA256` dans PowerShell).
> L'exe n'est pas signé numériquement : SmartScreen ou votre antivirus peut afficher un avertissement
> (courant avec PyInstaller) → **Informations complémentaires** → **Exécuter quand même**.

### Option 3 — Depuis les sources (développeurs)

```bash
git clone https://github.com/jonhsongabriel/johnson-download.git
cd johnson-download
pip install -r requirements.txt
python johnson_download.py
```

Pour la conversion **MP3** et la fusion vidéo+son en haute qualité, installez
[FFmpeg](https://www.gyan.dev/ffmpeg/builds/) (dans le PATH, ou placez `ffmpeg.exe` dans `ffmpeg_bin/`).
Sans FFmpeg, les vidéos sont téléchargées en fichier unique (qualité limitée) et le MP3 est indisponible.

---

## 🚀 Utilisation

### Télécharger un lien
1. Copiez un lien (Ctrl+C) puis ouvrez l'application — il se colle tout seul *(ou cliquez sur **📋 Coller**)*
2. Choisissez le **format**
3. Cliquez sur **⬇️ TÉLÉCHARGER**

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
├── johnson_download.py        # Code source (Python + Tkinter)
├── requirements.txt           # Dépendances Python
├── assets/                    # Logo et icône
├── ffmpeg_bin/                # (vide) placez ffmpeg.exe ici en développement
├── .github/workflows/release.yml   # Compile l'exe automatiquement
├── Installer Johnson Download.vbs   # Lance l'assistant d'installation (fenêtre à cocher)
├── installer.ps1 • desinstaller.ps1 • Desinstaller.vbs   # Assistant et désinstallation
├── Johnson Download.bat       # Lanceur direct via Python
└── README.md • LICENSE • CONTRIBUTING.md
```

---

## 🔨 Compilation depuis les sources

**Automatique (GitHub Actions)** : publiez un tag, l'exe est compilé puis ajouté aux Releases.

```bash
git tag v2.0.0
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

L'exécutable est créé dans `dist\Johnson Download.exe`.

---

## 🛠️ Dépannage

| Problème | Solution |
|---|---|
| « yt-dlp manquant » | `pip install -r requirements.txt` |
| Erreur SmartScreen | *Informations complémentaires* → *Exécuter quand même* |
| La vidéo ne se télécharge pas | `pip install -U yt-dlp` (les sites changent souvent) |
| MP3 impossible en mode sources | Installez FFmpeg (voir Installation, option 2) |
| L'antivirus signale l'exe | Faux positif fréquent avec PyInstaller ; comparez l'empreinte `SHA256.txt` ou compilez vous-même |
| La recherche échoue | Vérifiez votre connexion Internet, puis mettez à jour yt-dlp |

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

📲 **Comment faire** : composez `#111#` (MVola) ou ouvrez l'application MVola → *Transfert d'argent* →
entrez le numéro → montant → confirmez.

**Autres façons d'aider (gratuites)** : ⭐ une étoile sur le dépôt • 🐛 [signaler un bug](https://github.com/jonhsongabriel/johnson-download/issues/new) • 📢 en parler autour de vous.

---

## 📄 Licence

Distribué sous licence **MIT**. Voir [LICENSE](LICENSE).

<div align="center">

**Fait avec ❤️ par [Jonhson](https://github.com/jonhsongabriel)**

</div>
