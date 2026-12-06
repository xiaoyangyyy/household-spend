# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(r"expend|consum|household|budget|hies|hbs|living|cses|income|nhies|socio", re.I)
for name in ("next_kh_en.html", "next_na.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name, len(html), flush=True)
    links = re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    seen = set()
    n = 0
    for href, text in links:
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = href + " " + t
        if not keys.search(blob):
            continue
        if href in seen:
            continue
        seen.add(href)
        print(t[:160], "=>", href[:220])
        n += 1
        if n >= 30:
            break
    if n == 0:
        hits = keys.findall(html)
        print("keyword hits", len(hits), hits[:12])
    print("shown", n, flush=True)
