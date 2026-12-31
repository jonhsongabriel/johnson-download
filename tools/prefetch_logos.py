# -*- coding: utf-8 -*-
"""Télécharge tous les logos du catalogue en parallèle (pré-chauffe du cache)."""
import concurrent.futures
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from catalog import official, logos


def fetch(item):
    name, site = item
    try:
        p = logos.favicon_path(site)
        size = os.path.getsize(p) if p else 0
        return name, size
    except Exception as e:
        return name, -1


items = [(s.name, s.site) for s in official.ALL]
results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
    for name, size in ex.map(fetch, items):
        status = "OK" if size > 500 else ("PETIT" if size > 0 else "ECHEC")
        print(f"  [{status:6}] {name} ({size} o)")
        results.append(size > 500)
print(f"RESULTAT : {sum(results)}/{len(results)} logos disponibles")
