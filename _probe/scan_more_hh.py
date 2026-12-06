# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
print("==== IHS4 pdfs", flush=True)
html = (root / "next_mw_ihs4.html").read_text(encoding="utf-8", errors="replace")
for href in re.findall(r'href="([^"]+\.pdf[^"]*)"', html, re.I):
    print(href[:240])
keys = re.compile(r"expend|consum|household|budget|hies|hbs|living|income|welfare|poverty|enquete|enquête|dépense|depense", re.I)
for name in ("next_bw.html", "next_sn.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name, len(html), flush=True)
    seen = set()
    n = 0
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        if not keys.search(href + " " + t):
            continue
        if href in seen:
            continue
        seen.add(href)
        print(t[:140], "=>", href[:200])
        n += 1
        if n >= 18:
            break
    print("shown", n, flush=True)
