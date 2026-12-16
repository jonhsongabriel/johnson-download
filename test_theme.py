# -*- coding: utf-8 -*-
"""Test complet : widgets VIVANTS seulement."""
import sys
sys.path.insert(0, r"d:\logiciel de telechangement")
import tkinter as tk
import johnson_download as jd

DARK_SET = {"#0f1220", "#1b1f33", "#2b3050", "#243b66", "#14172b"}
LIGHT_SET = {"#f4f6fb", "#ffffff", "#d8dcec", "#dbe6ff"}

def scan(widget, out):
    if widget is not root:
        try:
            if widget.winfo_exists():
                out.append((type(widget).__name__, str(widget.cget("bg")),
                            (str(widget.cget("text")) or "")[:30]))
        except Exception:
            pass
    for c in widget.winfo_children():
        scan(c, out)

root = tk.Tk()
root.withdraw()
app = jd.JohnsonDownload(root)
root.update()

def check(name, expect_dark):
    out = []
    scan(root, out)
    wrong = DARK_SET if not expect_dark else LIGHT_SET
    bad = [w for w in out if w[1].lower() in wrong]
    print(f"[{name}] {'sombre' if expect_dark else 'clair'} -> "
          f"{'OK (' + str(len(out)) + ' widgets)' if not bad else str(len(bad)) + ' PROBLEMES'}")
    for w in bad[:10]:
        print("   ", w)
    return not bad

ok1 = check("initial", app.dark)
app.toggle_theme(); root.update()
ok2 = check("bascule A", not app.dark if False else app.dark)
app.toggle_theme(); root.update()
ok3 = check("bascule B", app.dark)
root.destroy()
print("RESULTAT:", "TOUT OK" if (ok1 and ok2 and ok3) else "PROBLEMES")
