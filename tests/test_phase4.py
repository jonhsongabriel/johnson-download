# -*- coding: utf-8 -*-
"""Tests Phase 4 — Link Inspector, Passport, Timeline, Collections."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tempfile

# Isolation AVANT tout import de storage
_test_dir = tempfile.mkdtemp()
os.environ["JD_DB_DIR"] = _test_dir

from core.inspector import human_size, inspect_url
from storage import db as store

passed = failed = 0


def check(name, cond):
    global passed, failed
    print(("  [OK]   " if cond else "  [FAIL] ") + name)
    passed, failed = passed + (1 if cond else 0), failed + (0 if cond else 1)


# Base de test isolée : la variable d'environnement est lue AVANT l'import
test_dir = tempfile.mkdtemp()
os.environ["JD_DB_DIR"] = test_dir
import storage.db as store  # noqa: E402  (import APRÈS le patch)

print("=== core.inspector (Link Inspector) ===")
info = inspect_url("https://example.com/")   # site de test IANA, stable
check("analyse d'un lien valide -> ok=True", info["ok"] is True)
check("domaine extrait", info["domain"] == "example.com")
check("protocole HTTPS", info["protocol"] == "HTTPS")
info2 = inspect_url("http://127.0.0.1/x")
check("lien privé refusé", info2["ok"] is False and "sécurité" in info2["error"].lower())
info3 = inspect_url("https://sousdomaine-inexistant-xyz123.example/")
check("DNS inexistant -> erreur claire", info3["ok"] is False)
check("human_size", human_size(1536) == "1.5 Ko" and human_size(0) == "")

print("=== storage.db (Passport / Timeline / Collections) ===")
store.add_history("MonFichier.pdf", "https://example.com/a.pdf", "PDF",
                  "deadbeef", 4096, r"C:\dl\MonFichier.pdf")
h = store.get_history()[0]
store.add_event(h["id"] if "id" in h else None, "finalisé", "MonFichier.pdf")
p = store.get_passport("MonFichier.pdf")
check("passport trouvé", p is not None and p["sha256"] == "deadbeef")
check("timeline contient un événement", any(e["kind"] == "finalisé"
                                            for e in p["events"]))
store.create_collection("Projet")
store.create_collection("Projet")          # doublon -> ignoré
check("collection créée sans doublon", store.list_collections() == ["Projet"])
store.add_to_collection("Projet", "MonFichier.pdf")
items = store.collection_items("Projet")
check("élément ajouté à la collection", len(items) == 1
      and items[0]["title"] == "MonFichier.pdf")

try:
    store._conn().close()
    import gc
    gc.collect()
except Exception:
    pass
if os.path.exists(store.DB_PATH):
    os.unlink(store.DB_PATH)

print(f"\n=== RESULTAT : {passed} OK, {failed} FAIL ===")
sys.exit(1 if failed else 0)
