# -*- coding: utf-8 -*-
import re
from pathlib import Path

out = open(r"D:\555\household-spend\_probe\links.txt", "w", encoding="utf-8")
needles = re.compile(
    r"expend|household|consum|living|budget|income|gasto|hogar|cheltu|venit|потрош|домаќ|стандард|կենս|ծախս",
    re.I,
)
for name in ("am_home.html", "md_home.html", "mk_home.html", "uy_home.html"):
    text = Path(r"D:\555\household-spend\_probe") .joinpath(name).read_text(encoding="utf-8", errors="replace")
    out.write(f"\n== {name} {len(text)} ==\n")
    for href, body in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.I | re.S):
        label = re.sub(r"<[^>]+>", " ", body)
        label = re.sub(r"\s+", " ", label).strip()
        if needles.search(label) or needles.search(href):
            out.write(f"{label[:140]} | {href[:180]}\n")
out.close()
