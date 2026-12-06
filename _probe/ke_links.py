# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_kedl.html").read_text(encoding="utf-8", errors="replace")
links = re.findall(r'href="(https://www\.knbs\.or\.ke/[^"]+)"[^>]*>(.*?)</a>', html, re.S)
seen = set()
for href, text in links:
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if href in seen or not t:
        continue
    seen.add(href)
    print(t[:140], "=>", href[:180])
print("---", len(seen))
