# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_et_hh.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    blob = t + " " + href
    if re.search(r"expend|consum|hces|hies|welfare|income|povert|survey|report|pdf|xlsx", blob, re.I):
        print(t[:160], "=>", href[:240])
        n += 1
        if n >= 40:
            break
print("shown", n)
print("files", re.findall(r'href="([^"]+\.(?:pdf|xlsx|xls|csv)[^"]*)"', html, re.I)[:20])
