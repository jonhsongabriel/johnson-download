# -*- coding: utf-8 -*-
"""
Johnson Download 3.0 — catalog/guides.py
Guides d'installation pas-à-pas, écrits pour un débutant (§3.F).
Aucune exécution automatique : le guide explique, l'utilisateur agit.
"""
GUIDES = {
    "Visual Studio Code": [
        "1. Cliquez sur « Télécharger » : le fichier VSCodeUserSetup-x64.exe est téléchargé depuis code.visualstudio.com (source officielle Microsoft).",
        "2. Une fois terminé, cliquez sur « Ouvrir l'installateur » (ou ouvrez le fichier depuis votre dossier Téléchargements).",
        "3. Cochez « J'accepte le contrat », puis laissez les options par défaut.",
        "4. IMPORTANT : cochez « Ajouter au PATH » et « Ouvrir avec Code » (clic droit).",
        "5. Cliquez sur Installer, puis Terminer. VS Code s'ouvre : vous pouvez coder.",
        "Astuce : dans VS Code, l'onglet Extensions permet d'ajouter le support Python, PHP, etc.",
    ],
    "Python": [
        "1. Cliquez sur « Télécharger » : vous arrivez sur python.org/downloads (site officiel).",
        "2. Cliquez sur le bouton jaune « Download Python 3.x.x » : python-3.x.x-amd64.exe se télécharge.",
        "3. Ouvrez l'installateur : COCHEZ ABSOLUMENT « Add Python to PATH » en bas, avant d'installer.",
        "4. Cliquez sur « Install Now » et patientez.",
        "5. À la fin, cliquez sur « Disable path length limit » si proposé, puis fermez.",
        "Vérification : ouvrez l'invite de commandes et tapez  python --version",
    ],
    "Git": [
        "1. Cliquez sur « Télécharger » : vous voyez les releases officielles de Git pour Windows (GitHub git-for-windows).",
        "2. Téléchargez le fichier 64-bit Git for Windows Setup.",
        "3. Ouvrez-le, cliquez sur Next : les options par défaut conviennent.",
        "4. Choisissez votre éditeur (VS Code si installé), puis Next jusqu'à Installer.",
        "5. Vérification : invite de commandes →  git --version",
    ],
    "Mozilla Firefox": [
        "1. Cliquez sur « Télécharger » : le fichier Firefox Setup provient de download.mozilla.org (officiel).",
        "2. Ouvrez l'installateur, cliquez sur Installer.",
        "3. Firefox s'ouvre : il devient votre navigateur. Vous pouvez l'ajouter à la barre des tâches.",
    ],
    "VLC media player": [
        "1. Cliquez sur « Télécharger » : vous êtes sur get.videolan.org (officiel, Projet VideoLAN).",
        "2. Ouvrez le fichier vlc-x.x.x-win64.exe, choisissez la langue, puis Suivant.",
        "3. Laissez les composants par défaut, Installer, puis Fermer.",
        "4. Ouvrez un fichier vidéo avec VLC : clic droit → Ouvrir avec → VLC.",
    ],
    "7-Zip": [
        "1. Cliquez sur « Télécharger » : le fichier 7zxxxx-x64.exe vient de 7-zip.org (officiel).",
        "2. Ouvrez-le, cliquez sur Install, puis Close. C'est tout, très rapide.",
        "3. Utilisation : clic droit sur un fichier ZIP/RAR → 7-Zip → Extraire ici.",
    ],
    "Node.js": [
        "1. Cliquez sur « Télécharger » : vous arrivez sur nodejs.org (officiel).",
        "2. Choisissez la version LTS (recommandée pour la plupart des utilisateurs).",
        "3. Ouvrez node-x.x.x-x64.msi, Next, acceptez la licence, Next, Install.",
        "4. Vérification : invite de commandes →  node --version   et   npm --version",
    ],
}


def get(name):
    """Guide du logiciel (liste d'étapes) ou liste générique."""
    if name in GUIDES:
        return GUIDES[name]
    return [
        f"1. Cliquez sur « Télécharger » : le fichier provient du site officiel de {name}.",
        "2. Ouvrez le fichier téléchargé depuis votre dossier Téléchargements.",
        "3. Suivez les instructions de l'installateur officiel.",
        "4. Ne téléchargez jamais le logiciel depuis un autre site que l'officiel.",
    ]
