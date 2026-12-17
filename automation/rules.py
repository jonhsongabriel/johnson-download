# -*- coding: utf-8 -*-
"""
Johnson Download — automation/rules.py
Automation Studio (CDC §6) : règles « Quand X alors Y » sans programmer.

Déclencheurs supportés :
- download_finished  : un téléchargement se termine
- file_type_is       : condition — extension du fichier
Conditions simples, actions sûres :
- move_to_category   : classement automatique (déjà actif)
- notify             : notification Windows
- compute_sha256     : empreinte dans le Passport (déjà actif)
- write_log          : note dans le journal

Interdits absolus (CDC §6) : jamais exécuter un fichier téléchargé,
jamais de boucle infinie (une règle ne déclenche pas d'autre règle).
"""
from __future__ import annotations

import json
import os

RULES_PATH = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                          "JohnsonDownload", "rules.json")

DEFAULT_RULES = [
    {
        "name": "Classement automatique",
        "trigger": "download_finished",
        "conditions": [],
        "actions": [{"type": "move_to_category"}],
        "enabled": True,
    },
    {
        "name": "Empreinte SHA-256",
        "trigger": "download_finished",
        "conditions": [],
        "actions": [{"type": "compute_sha256"}],
        "enabled": True,
    },
    {
        "name": "Notification",
        "trigger": "download_finished",
        "conditions": [],
        "actions": [{"type": "notify"}],
        "enabled": True,
    },
]


def load_rules() -> list[dict]:
    try:
        with open(RULES_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return [dict(r) for r in DEFAULT_RULES]


def save_rules(rules: list[dict]) -> None:
    os.makedirs(os.path.dirname(RULES_PATH), exist_ok=True)
    with open(RULES_PATH, "w", encoding="utf-8") as fh:
        json.dump(rules, fh, ensure_ascii=False, indent=2)


def run_rules(context: dict, log=print) -> None:
    """
    Exécute les règles activées pour l'événement 'download_finished'.
    context = {path, title, url, fmt, category, notify, log}
    Les règles ne se déclenchent pas entre elles (anti-boucle).
    """
    for rule in load_rules():
        if not rule.get("enabled") or rule.get("trigger") != "download_finished":
            continue
        path = context.get("path") or ""
        ext = os.path.splitext(path)[1].lower()
        ok = True
        for cond in rule.get("conditions", []):
            if cond.get("type") == "file_type_is":
                if ext != cond.get("value", "").lower():
                    ok = False
        if not ok:
            continue
        for action in rule.get("actions", []):
            try:
                a = action.get("type")
                if a == "notify":
                    context.get("notify")(rule["name"], "Terminé : "
                                          + os.path.basename(path))
                elif a == "write_log":
                    log(f"⚙ Règle « {rule['name']} » appliquée à "
                        f"{os.path.basename(path)}")
                # move_to_category & compute_sha256 sont déjà natifs
                # (category_for + _finish) — listés pour transparence.
            except Exception as e:
                log(f"⚠ Règle « {rule.get('name')} » : {e}")
