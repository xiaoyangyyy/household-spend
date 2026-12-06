# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_zm.html").read_text(encoding="utf-8", errors="replace")
seen = set()
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if not re.search(r"survey|report|publication|living|poverty|budget|lcms|income", t + href, re.I):
        continue
    if href in seen:
        continue
    seen.add(href)
    print(t[:140], "=>", href[:200])
    n += 1
    if n >= 25:
        break
print("shown", n)
