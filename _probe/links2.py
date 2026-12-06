# -*- coding: utf-8 -*-
import re
from pathlib import Path

out = open(r"D:\555\household-spend\_probe\links2.txt", "w", encoding="utf-8")
needles = re.compile(r"expend|consum|cheltu|venit|xlsx|xls|px|budget|coicop|structure|food|gasto|потрош|домаќ|табел", re.I)
for name in ("md_hbs.html", "md_living.html", "mk_living.html"):
    text = (Path(r"D:\555\household-spend\_probe") / name).read_text(encoding="utf-8", errors="replace")
    out.write(f"\n== {name} {len(text)} ==\n")
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    if title:
        out.write("TITLE " + re.sub(r"\s+", " ", title.group(1)).strip()[:200] + "\n")
    seen = set()
    for href, body in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.I | re.S):
        label = re.sub(r"<[^>]+>", " ", body)
        label = re.sub(r"\s+", " ", label).strip()
        if needles.search(label) or needles.search(href):
            key = (label[:80], href[:160])
            if key in seen:
                continue
            seen.add(key)
            out.write(f"{label[:160]} | {href[:200]}\n")
out.close()
