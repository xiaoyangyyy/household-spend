# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(r"expend|consum|household|budget|hies|hbs|living|income|welfare|socio", re.I)
for name in ("next_la.html", "next_et.html", "next_ug.html", "next_fj.html", "next_na_hh.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name, len(html), flush=True)
    seen = set()
    n = 0
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = href + " " + t
        if not keys.search(blob):
            continue
        if href in seen:
            continue
        seen.add(href)
        print(t[:150], "=>", href[:220])
        n += 1
        if n >= 20:
            break
    if n == 0:
        hits = keys.findall(html)
        print("keyword hits", len(hits), hits[:8])
    print("shown", n, flush=True)
