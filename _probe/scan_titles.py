# -*- coding: utf-8 -*-
import re
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")

html = (ROOT / "next_ne_ehcvm.html").read_text(encoding="utf-8", errors="replace")
print("==== NIGER LINKS", flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+\.pdf[^"]*)"[^>]*>(.*?)</a>', html, re.S | re.I):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    print(t[:160], "=>", href[:200])
    n += 1
print("pdf anchors", n)

html = (ROOT / "next_ml_emop.html").read_text(encoding="utf-8", errors="replace")
print("\n==== MALI EMOP", flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    if not re.search(r"eq/|emop|ranuel|tab-", href, re.I):
        continue
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        continue
    print(t[:160], "=>", href[:180])
    n += 1
    if n >= 25:
        break
print("shown", n)
