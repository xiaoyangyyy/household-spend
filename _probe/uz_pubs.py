# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_uzpub.html").read_text(encoding="utf-8", errors="replace")
links = re.findall(r'href="(/en/publications/[^"]+)"[^>]*>\s*([^<]+)', html)
print("pubs", len(links))
for href, text in links:
    print(re.sub(r"\s+", " ", text).strip()[:140], "=>", href)
