## Johnson Download v2.8.2 — Protection du code + bouton Mise à jour

### 📥 Installation (le plus simple)
1. Téléchargez **`Johnson-Download-Setup.exe`** (ci-dessous, section *Assets*)
2. Double-cliquez, cochez vos options (raccourci Bureau, menu Démarrer, démarrage de Windows, lancement final)
3. Cliquez sur *Installer*, puis *Terminer* — rien d'autre à installer (Python et FFmpeg sont inclus)

Pas envie d'installer ? Prenez **`Johnson-Download-Portable.exe`** : double-clic, c'est lancé.

> 🛡️ Si Windows SmartScreen affiche un avertissement : **Informations complémentaires** → **Exécuter quand même**
> (le logiciel libre n'est pas signé numériquement). Les empreintes SHA-256 sont dans `SHA256.txt`.

### 🔒 Protection du code source (CDC 9)
- Les modules (`core/`, `storage/`, `automation/`) sont packagés en **bytecode compilé** : le code Python n'est pas lisible dans l'exe
- L'attribution de l'auteur (RATSIMBAHERISON Jonhson) est **vérifiée automatiquement au démarrage** : toute redistribution du code doit conserver son nom (licence MIT)
- Voir `NOTICE.md` dans le dépôt pour la procédure de signalement en cas de copie

### 🔔 Bouton Mise à jour
- Nouveau bouton dans la barre d'outils : vérifie sur GitHub Releases si une version plus récente existe
- Si oui, un message propose d'ouvrir la page de téléchargement — vous restez toujours à jour

### ✅ Conformité avec le cahier des charges 3.0 (phase 4)
- Link Inspector, Download Passport, Timeline, Collections, Automation Studio
- Sécurité anti-SSRF, historique SQLite, 34 tests unitaires

### 🔧 Corrections
- Recherche : les cartes s'affichent correctement avec les images
- Écriture du nom de l'auteur : **Jonhson** (pas Johnson)

---

❤️ **Ce projet est 100 % gratuit.** Si l'application vous est utile, un don **MVola** (034 37 371 79) ou **PayPal** me ferait vraiment plaisir —
liens sur la page principale du dépôt : https://github.com/jonhsongabriel/johnson-download
