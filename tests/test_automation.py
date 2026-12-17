# -*- coding: utf-8 -*-
"""Tests Automation Studio (CDC §6) : règles, conditions, anti-boucle."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from automation import rules as auto

passed = failed = 0


def check(name, cond):
    global passed, failed
    print(("  [OK]   " if cond else "  [FAIL] ") + name)
    passed, failed = passed + (1 if cond else 0), failed + (0 if cond else 1)


# Base de règles isolée
tmp = tempfile.mkdtemp()
auto.RULES_PATH = os.path.join(tmp, "rules.json")

print("=== automation.rules ===")
rules = auto.load_rules()
check("règles par défaut chargées (3)", len(rules) == 3)
check("toutes activées par défaut", all(r.get("enabled") for r in rules))

# Sauvegarde / rechargement
rules[0]["enabled"] = False
auto.save_rules(rules)
reloaded = auto.load_rules()
check("désactivation persistée", reloaded[0]["enabled"] is False)

# Exécution : condition file_type_is
notified = []
logged = []
ctx = {"path": r"C:\dl\rapport.pdf", "title": "rapport.pdf",
       "notify": lambda t, m: notified.append(m), "log": logged.append}
rule_pdf = {
    "name": "PDF -> notification",
    "trigger": "download_finished",
    "conditions": [{"type": "file_type_is", "value": ".pdf"}],
    "actions": [{"type": "notify"}, {"type": "write_log"}],
    "enabled": True,
}
auto.save_rules([rule_pdf])
auto.run_rules(ctx, log=logged.append)
check("règle PDF déclenchée pour .pdf", len(notified) == 1)
ctx2 = {"path": r"C:\dl\photo.jpg", "title": "photo.jpg",
        "notify": lambda t, m: notified.append(m), "log": logged.append}
auto.run_rules(ctx2, log=logged.append)
check("règle PDF NON déclenchée pour .jpg", len(notified) == 1)

# Règle désactivée -> rien
rule_pdf["enabled"] = False
auto.save_rules([rule_pdf])
ctx3 = {"path": r"C:\dl\rapport2.pdf", "notify": lambda t, m: notified.append(m),
        "log": logged.append}
auto.run_rules(ctx3, log=logged.append)
check("règle désactivée = aucune action", len(notified) == 1)

# Aucune exception même avec règles corrompues
auto.save_rules([{"name": "cassée", "trigger": "download_finished",
                  "conditions": [], "actions": [{"type": "inconnue"}],
                  "enabled": True}])
auto.run_rules(ctx, log=logged.append)  # ne doit PAS lever
check("action inconnue -> pas de crash", True)

print(f"\n=== RESULTAT : {passed} OK, {failed} FAIL ===")
sys.exit(1 if failed else 0)
