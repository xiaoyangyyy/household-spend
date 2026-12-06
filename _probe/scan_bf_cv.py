# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_bf_cv.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
for href in re.findall(r'href="([^"]+\.pdf[^"]*)"', html, re.I):
    print("PDF", href[:240])
print("---")
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if re.search(r"ehcvm|consomm|dépense|depense|pauvret|ménage|menage|rapport|2018|2021", t + href, re.I):
        print(t[:150], "=>", href[:220])
        n += 1
        if n >= 25:
            break
print("shown", n)
