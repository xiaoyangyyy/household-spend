# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(
    r"expend|consum|household|budget|hies|hbs|living|income|spend|food",
    re.I,
)
for name in ("next_bd.html", "next_np.html", "next_ke.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name, len(html))
    links = re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    n = 0
    seen = set()
    for href, text in links:
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = href + " " + t
        if not keys.search(blob):
            continue
        key = href
        if key in seen:
            continue
        seen.add(key)
        print(t[:140], "=>", href[:200])
        n += 1
        if n >= 40:
            break
    print("shown", n)
