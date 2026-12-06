# -*- coding: utf-8 -*-
import re
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("next_ml.html", "next_ne.html"):
    html = (ROOT / name).read_text(encoding="utf-8", errors="replace")
    print("\n====", name, len(html), flush=True)
    seen = set()
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = (t + " " + href).lower()
        if not re.search(r"ehcvm|consomm|dépense|depense|ménage|menage|pauvre|budget|condition", blob):
            continue
        key = (t[:80], href[:160])
        if key in seen:
            continue
        seen.add(key)
        print(t[:140], "=>", href[:220])
        if len(seen) >= 30:
            break
    print("shown", len(seen))
