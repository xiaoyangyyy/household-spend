# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
for name in ("next_kees.html", "next_kesa.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name)
    files = re.findall(r'href="([^"]+\.(?:pdf|xlsx|xls|csv))"', html, re.I)
    seen = set()
    for href in files:
        if href in seen:
            continue
        seen.add(href)
        print(href)
    print("count", len(seen))
