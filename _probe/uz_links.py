# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_uz.html").read_text(encoding="utf-8", errors="replace")
hrefs = re.findall(r'href="([^"]+)"[^>]*>([^<]{0,160})', html)
seen = set()
keys = ("publ", "budget", "household", "consum", "expend", "living", "income", "survey", "open-data", "ochiq")
for href, text in hrefs:
    t = re.sub(r"\s+", " ", text).strip()
    key = href + "|" + t
    if key in seen:
        continue
    blob = (href + " " + t).lower()
    if any(k in blob for k in keys):
        seen.add(key)
        print(t[:120], "=>", href[:180])
print("---", len(seen))
