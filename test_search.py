# -*- coding: utf-8 -*-
"""Vérification post-correction : la recherche marche-t-elle maintenant ?"""
import sys
sys.path.insert(0, r"d:\logiciel de telechangement")
import johnson_download as j
import yt_dlp

print("=== RETEST après corrections ===\n")
for source, prefix in [("YouTube", "ytsearch"), ("Tout", "all")]:
    print(f"--- Source : {source} ---")
    opts = {"quiet": True, "no_warnings": True,
            "extract_flat": True, "skip_download": True}
    entries = []
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            if prefix == "all":
                import concurrent.futures
                def fetch(key):
                    try:
                        sub = ydl.extract_info(f"{key}:musique", download=False)
                        return (sub or {}).get("entries") or []
                    except Exception as e:
                        print(f"    {key}: ERREUR {e}")
                        return []
                with concurrent.futures.ThreadPoolExecutor(
                        max_workers=len(j.SEARCH_ALL_SOURCES)) as ex:
                    for lst in ex.map(fetch, j.SEARCH_ALL_SOURCES):
                        entries.extend(lst)
            else:
                info = ydl.extract_info(f"{prefix}40:musique", download=False)
                entries = (info or {}).get("entries") or []
        results = []
        for e in entries:
            if not e:
                continue
            url = e.get("webpage_url") or e.get("url") or ""
            ie = e.get("ie_key") or e.get("extractor") or ""
            if not url.startswith("http") and e.get("id") and "youtube" in str(ie).lower():
                url = "https://www.youtube.com/watch?v=" + e["id"]
            if not url.startswith("http"):
                continue
            eid = e.get("id") or ""
            thumb = e.get("thumbnail") or ""
            if not thumb and eid and "youtube" in str(ie).lower():
                thumb = f"https://i.ytimg.com/vi/{eid}/mqdefault.jpg"
            results.append({"title": (e.get("title") or "").strip() or "(sans titre)",
                            "url": url, "thumb": thumb,
                            "kind": str(ie).split(":")[-1]})
        thumbs = sum(1 for r in results if r["thumb"])
        print(f"  resultats : {len(results)} | avec image : {thumbs}")
        for r in results[:3]:
            print(f"    - {r['title'][:45]} | kind={r['kind']} | img={'oui' if r['thumb'] else 'NON'}")
        print(f"  >>> {'REUSSI' if results and thumbs == len(results) else 'INCOMPLET'}")
    except Exception as e:
        print(f"  EXCEPTION : {e}")
    print()
