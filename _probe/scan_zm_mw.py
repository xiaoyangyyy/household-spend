# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(r"expend|consum|household|budget|hies|hbs|living|income|welfare|ihs|ihes", re.I)
for name in ("next_zm.html", "next_mw.html"):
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
        if n >= 25:
            break
    if n == 0:
        print("keyword hits", len(keys.findall(html)))
    print("shown", n, flush=True)
