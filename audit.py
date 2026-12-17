# -*- coding: utf-8 -*-
"""Audit automatique Johnson Download v2.5 vs cahier des charges 3.0."""
import ast, os

src = open(r"d:\logiciel de telechangement\johnson_download.py", encoding="utf-8").read()

checks = {
    # Moteur
    "Reprise (.part)":            ".part" in src,
    "Multi-connexions":           "concurrent_fragment_downloads" in src,
    "Retries configurables":      '"retries"' in src,
    "Notifications Windows":      "def notify_windows" in src,
    "Classement auto fichiers":   "def category_for" in src,
    "File d'attente":             "def add_to_queue" in src,
    "Historique + export CSV":    "def export_history" in src,
    "SHA-256":                    "sha256" in src,
    "Pause/Reprise (bouton)":     "def pause" in src.lower(),
    "Planification":              "schedul" in src.lower(),
    "Limitation de vitesse":      "ratelimit" in src.lower(),
    "Espace disque verifie":      "disk_usage" in src,
    # Securite
    "Anti-SSRF (IP privees)":     "is_private" in src or "ipaddress" in src,
    "safe_filename (paths)":      "def safe_filename" in src,
    # Intelligence
    "Clipboard auto-detect":      "_on_focus" in src,
    # Architecture
    "SQLite":                     "sqlite" in src.lower(),
    "Tests unitaires (tests/)":   os.path.isdir(r"d:\logiciel de telechangement\tests"),
    "CI GitHub Actions":          os.path.isdir(r"d:\logiciel de telechangement\.github\workflows"),
    "Fichiers instal. propres":   os.path.exists(r"d:\logiciel de telechangement\installer.py"),
}

print("=== AUDIT JOHNSON DOWNLOAD v2.5 vs CDC 3.0 ===")
ok = sum(1 for v in checks.values() if v)
for k, v in checks.items():
    print(("  [OK]     " if v else "  [ABSENT] ") + k)
print(f"\nScore : {ok}/{len(checks)}")

# Lignes de code
n = sum(1 for _ in open(r"d:\logiciel de telechangement\johnson_download.py", encoding="utf-8"))
print(f"\nCode : {n} lignes, 1 fichier principal (monolithique)")
