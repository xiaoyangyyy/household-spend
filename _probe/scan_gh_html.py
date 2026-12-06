# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\gh_surveys.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html))
for match in re.findall(r".{0,80}(glss|GLSS|living standard|expenditure|household).{0,80}", html, re.I):
    pass
hits = re.findall(r".{0,60}(?:glss|living standard|expenditure|\\.pdf).{0,80}", html, re.I)
print("hits", len(hits))
for item in hits[:40]:
    print(re.sub(r"\s+", " ", item)[:200])
print("--- pdf ---")
for item in re.findall(r"https?://[^\"'\\ ]+\.pdf", html)[:20]:
    print(item[:240])
for item in re.findall(r"/[^\"'\\ ]+\.pdf", html)[:20]:
    print(item[:240])
