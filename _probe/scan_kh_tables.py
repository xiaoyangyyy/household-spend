# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_kh_tables.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    blob = t + " " + href
    if re.search(r"expend|consum|household|cses|income|budget|socio", blob, re.I):
        print(t[:140], "=>", href[:220])
        n += 1
print("shown", n)
print("files", len(re.findall(r'href="[^"]+\.(?:pdf|xlsx|xls|csv)', html, re.I)))
