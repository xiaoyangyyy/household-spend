# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_mw_pubs.html").read_text(encoding="utf-8", errors="replace")
print("pdfs", flush=True)
for href in re.findall(r'href="([^"]+\.pdf[^"]*)"', html, re.I):
    print(href[:240])
print("--- titles")
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if re.search(r"IHS|household|expend|consum|poverty|report", t, re.I):
        print(t[:160], "=>", href[:200])
        n += 1
        if n >= 30:
            break
print("shown", n)
