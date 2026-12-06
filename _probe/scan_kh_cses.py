# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_kh_cses.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
for match in re.finditer(r'href="([^"]+\.(?:pdf|xlsx|xls|csv)[^"]*)"', html, re.I):
    print("FILE", match.group(1)[:250])
print("--- titles ---")
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        continue
    if re.search(r"report|table|expend|consum|20\d\d|download|pdf", t + href, re.I):
        print(t[:140], "=>", href[:200])
