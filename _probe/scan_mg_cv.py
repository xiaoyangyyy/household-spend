# -*- coding: utf-8 -*-
import re
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("next_mg_cv.html", "next_gn_enq.html"):
    html = (ROOT / name).read_text(encoding="utf-8", errors="replace")
    print("\n====", name, flush=True)
    n = 0
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = (t + " " + href).lower()
        if not re.search(r"pdf|ehcvm|consomm|dépense|depense|pauvre|elep|budget|ménage|menage|rapport", blob):
            continue
        if href.startswith("#") or "facebook" in href or "twitter" in href:
            continue
        print(t[:140], "=>", href[:220])
        n += 1
        if n >= 30:
            break
    print("shown", n)
