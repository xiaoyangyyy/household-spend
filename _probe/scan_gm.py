# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_gm.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html), flush=True)
title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
if title:
    print("TITLE", re.sub(r"\s+", " ", title.group(1))[:160])
n = 0
seen = set()
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    blob = (t + " " + href).lower()
    if not re.search(r"hies|his|ehcvm|household|expend|consum|pover|budget|survey|ihs", blob):
        continue
    if href in seen:
        continue
    seen.add(href)
    print(t[:140], "=>", href[:220])
    n += 1
    if n >= 30:
        break
print("shown", n, flush=True)
print("--- lr ---")
lr = Path(r"D:\555\household-spend\_probe\next_lr.html").read_text(encoding="utf-8", errors="replace")
print(re.sub(r"\s+", " ", lr)[:500])
