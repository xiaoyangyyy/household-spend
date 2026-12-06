# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_mw_ihs.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
for href in re.findall(r'href="([^"]+\.(?:pdf|xlsx|xls|csv)[^"]*)"', html, re.I):
    print("FILE", href[:250])
print("---")
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if re.search(r"pdf|report|expend|consum|download|table", t + href, re.I):
        print(t[:140], "=>", href[:220])
        n += 1
        if n >= 30:
            break
print("shown", n)
