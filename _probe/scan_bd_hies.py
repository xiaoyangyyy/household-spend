# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_bd_hies.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html))
links = re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
seen = set()
for href, text in links:
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    low = (href + " " + t).lower()
    if href in seen:
        continue
    if any(k in low for k in ("pdf", "xls", "hies", "income", "expenditure", "poverty", "ব্যয়", "আয়", "download", "file")):
        seen.add(href)
        print(t[:140], "=>", href[:220])
print("---", len(seen))
pdfs = re.findall(r"https?://[^\"'\s>]+\.pdf", html, re.I)
print("raw pdf", len(pdfs))
for pdf in pdfs[:30]:
    print(pdf[:220])
