# -*- coding: utf-8 -*-
import re
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("next_ne_ehcvm.html", "next_ml_cv.html", "next_ml_emop.html"):
    html = (ROOT / name).read_text(encoding="utf-8", errors="replace")
    print("\n====", name, flush=True)
    n = 0
    for href in re.findall(r'href="([^"]+)"', html, re.I):
        if not re.search(r"pdf|ehcvm|consomm|dépense|depense|pauvre|emop|rapport", href, re.I):
            continue
        if href.startswith("#") or "font-awesome" in href or "css" in href:
            continue
        print(href[:240])
        n += 1
        if n >= 40:
            break
    print("shown", n)
