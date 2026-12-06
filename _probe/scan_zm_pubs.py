# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_zm_pubs.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if re.search(r"expend|consum|household|lcms|living|budget|income|poverty|welfare", t + href, re.I):
        print(t[:150], "=>", href[:220])
        n += 1
        if n >= 25:
            break
print("shown", n)
print("pdfs", len(re.findall(r'\.pdf', html, re.I)))
