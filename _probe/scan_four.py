# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(r"expend|consum|household|budget|hies|hbs|living|glss|cses|income", re.I)
for name in ("next_bt.html", "next_na.html", "next_kh.html", "next_gh.html"):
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
        print(t[:140], "=>", href[:200])
        n += 1
        if n >= 25:
            break
    print("shown", n, flush=True)
