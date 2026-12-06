# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\na_pubs.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html))
for href in sorted(set(re.findall(r'href="([^"]+)"', html))):
    if ".pdf" in href.lower() or "publication" in href.lower() or "download" in href.lower():
        print(href[:240])
print("--- titles ---")
for title in re.findall(r"<h[1-3][^>]*>(.*?)</h[1-3]>", html, re.S | re.I)[:25]:
    t = re.sub(r"<[^>]+>", " ", title)
    t = re.sub(r"\s+", " ", t).strip()
    if t:
        print(t[:160])
