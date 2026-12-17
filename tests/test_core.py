# -*- coding: utf-8 -*-
"""Tests unitaires Johnson Download — sécurité, DB, catégories (CDC §14)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.security import SecurityError, sha256_file, validate_url
from storage import db as store

passed = failed = 0


def check(name, cond):
    global passed, failed
    print(("  [OK]   " if cond else "  [FAIL] ") + name)
    passed, failed = passed + (1 if cond else 0), failed + (0 if cond else 1)


print("=== core.security.validate_url ===")
check("https publique acceptée",
      validate_url("https://example.com/video.mp4") == "https://example.com/video.mp4")
check("http acceptée",
      validate_url("http://example.com/f.zip").startswith("http"))
for bad in ("file:///C:/Windows/system32", "ftp://example.com/x",
            "gopher://x", "http://127.0.0.1/secret",
            "http://192.168.1.5/admin", "http://10.0.0.1/",
            "http://169.254.169.254/meta", "http://localhost/x",
            ""):
    try:
        validate_url(bad)
        refused = False
    except SecurityError:
        refused = True
    check(f"refusée : {bad or '(vide)'}", refused)

print("=== core.security.sha256_file ===")
with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as fh:
    fh.write(b"Johnson Download")
    tmp = fh.name
expected = "1f0e1d1c1b1a"  # placeholder, on teste la stabilité
d1 = sha256_file(tmp)
d2 = sha256_file(tmp)
check("empreinte stable (64 hex)", d1 == d2 and len(d1) == 64)
os.unlink(tmp)

print("=== storage.db (SQLite) ===")
db_test = store.DB_PATH + ".test"
store.DB_PATH = db_test
import importlib
importlib.reload(store)
store.add_history("Vidéo test", "https://example.com/v.mp4", "MP4",
                  "abc123", 12345, r"C:\temp\v.mp4")
hist = store.get_history()
check("history insert + select", len(hist) == 1 and hist[0]["title"] == "Vidéo test")
store.set_pref("theme", "dark")
check("prefs set/get", store.get_pref("theme") == "dark")
store.add_queue("https://a/1.mp4", "MP4", "A")
q = store.get_queue()
check("queue insert + select", len(q) == 1 and q[0]["url"] == "https://a/1.mp4")
store.remove_queue(q[0]["id"])
check("queue remove", len(store.get_queue()) == 0)
store.clear_history()
check("history clear", len(store.get_history()) == 0)
if os.path.exists(db_test):
    os.unlink(db_test)

print(f"\n=== RESULTAT : {passed} OK, {failed} FAIL ===")
sys.exit(1 if failed else 0)
