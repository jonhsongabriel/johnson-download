## Johnson Download — correctifs et installateur unique

### 📥 Installation (le plus simple)
1. Téléchargez **`Johnson-Download-Setup.exe`** (ci-dessous, section *Assets*)
2. Double-cliquez, cochez vos options (raccourci Bureau, menu Démarrer, démarrage de Windows, lancement final)
3. Cliquez sur *Installer*, puis *Terminer* — rien d'autre à installer (Python et FFmpeg sont inclus)

Pas envie d'installer ? Prenez **`Johnson-Download-Portable.exe`** : double-clic, c'est lancé.

> 🛡️ Si Windows SmartScreen affiche un avertissement : **Informations complémentaires** → **Exécuter quand même**
> (le logiciel libre n'est pas signé numériquement). Les empreintes SHA-256 sont dans `SHA256.txt`.

### 🔧 Changements
- **Correctif** : l'onglet « Télécharger un lien » affiche de nouveau le choix du format et le bouton *Télécharger maintenant* ; le bouton *Inspecter* ne plante plus
- **Installateur unique** : un vrai `Setup.exe` (assistant graphique, sans fenêtre noire, désinstallation depuis *Paramètres → Applications*) remplace les anciens installateurs
- Les tests unitaires fonctionnent partout ; une vérification automatique (GitHub Actions) détecte désormais ce type d'erreur avant publication

---

❤️ **Ce projet est 100 % gratuit.** Si l'application vous est utile, un don **MVola** (034 37 371 79) ou **PayPal** me ferait vraiment plaisir —
liens sur la page principale du dépôt : https://github.com/jonhsongabriel/johnson-download
