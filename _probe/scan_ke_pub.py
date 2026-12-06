# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
keys = re.compile(r"household|budget|expenditure|consumption|kihbs|welfare|poverty|living", re.I)
for name in ("next_kees.html", "next_kesa.html"):
    html = (root / name).read_text(encoding="utf-8", errors="replace")
    print("====", name)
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
    if n == 0:
        titles = re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", html, re.S)
        for title in titles[:12]:
            t = re.sub(r"<[^>]+>", " ", title)
            print("H", re.sub(r"\s+", " ", t).strip()[:140])
        pdfs = re.findall(r'href="([^"]+\.pdf)"', html, re.I)
        print("pdfs", len(pdfs))
        for pdf in pdfs[:15]:
            print(pdf[:200])
    print("shown", n)
