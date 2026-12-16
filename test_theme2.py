# -*- coding: utf-8 -*-
"""Test cible : apres bascule, liste les widgets VIVANTS qui restent sombres."""
import sys
sys.path.insert(0, r"d:\logiciel de telechangement")
import tkinter as tk
import johnson_download as jd

root = tk.Tk()
root.withdraw()
app = jd.JohnsonDownload(root)
root.update()

def scan(widget, out):
    try:
        if widget.winfo_exists() and widget is not root:
            out.append((type(widget).__name__, str(widget.cget("bg")),
                        (str(widget.cget("text")) or "")[:30]))
    except Exception:
        pass
    for c in widget.winfo_children():
        scan(c, out)

def alive_dark():
    out = []
    scan(root, out)
    return [w for w in out if w[1].lower() in ("#0f1220", "#1b1f33", "#2b3050", "#243b66")]

app.toggle_theme()
root.update()
bad = alive_dark()
print(f"Apres bascule clair : {len(bad)} widgets sombres VIVANTS")
for w in bad[:15]:
    print("   ", w)
root.destroy()
