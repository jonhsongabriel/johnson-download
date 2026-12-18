# Johnson Download — Guide de contribution

Merci de vouloir contribuer ! 🎉 Voici comment faire, simplement.

## 🐛 Signaler un bug

1. Ouvrez une [Issue](../../issues/new)
2. Titre clair, par exemple : *« Erreur lors du téléchargement TikTok »*
3. Décrivez :
   - Ce que vous avez fait (lien, format choisi)
   - Ce qui s'est passé (message d'erreur du journal)
   - Votre version de Windows

## 💡 Proposer une fonctionnalité

Ouvrez une Issue avec le label **enhancement** et expliquez :
- Ce que vous voulez pouvoir télécharger/faire
- Pourquoi ce serait utile

## 🔧 Contribuer au code

```bash
# 1. Forkez le dépôt, puis :
git clone https://github.com/jonhsongabriel/johnson-download.git
cd johnson-download
pip install -r requirements.txt

# 2. Créez une branche
git checkout -b ma-fonctionnalite

# 3. Modifiez, testez, puis committez
git commit -m "Description claire du changement"

# 4. Poussez et ouvrez une Pull Request
git push origin ma-fonctionnalite
```

## 📏 Règles du code

- Python 3.8+ uniquement
- Interface en français (l'application vise un public francophone)
- Testez votre changement avant de proposer une PR
- Gardez le code dans un seul fichier (`johnson_download.py`) tant que possible : la structure est volontairement simple

Merci ! ❤️
