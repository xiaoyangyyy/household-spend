# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_cm.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
seen = set()
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    blob = (t + " " + href).lower()
    if not re.search(r"ecam|ehcvm|menage|ménage|consomm|depense|dépense|pauvre|budget|enquete|enquête|condition", blob):
        continue
    if href in seen:
        continue
    seen.add(href)
    print(t[:140], "=>", href[:220])
    n += 1
    if n >= 40:
        break
print("shown", n, flush=True)
