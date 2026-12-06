# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_uzlive.html").read_text(encoding="utf-8", errors="replace")
print("pdf", len(re.findall(r"\.pdf", html, re.I)))
print("xls", len(re.findall(r"\.xls", html, re.I)))
links = re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
seen = set()
for href, text in links:
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if href in seen:
        continue
    low = (href + " " + t).lower()
    if any(k in low for k in (".pdf", ".xls", "download", "file", "living", "social", "year")):
        seen.add(href)
        print(t[:120], "=>", href[:220])
print("---", len(seen))
