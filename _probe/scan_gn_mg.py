# -*- coding: utf-8 -*-
import re
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("next_gn.html", "next_mg.html", "next_cm.html", "next_mr.html"):
    html = (ROOT / name).read_text(encoding="utf-8", errors="replace")
    print("\n====", name, len(html), flush=True)
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print("TITLE", re.sub(r"\s+", " ", title.group(1))[:160])
    n = 0
    seen = set()
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        blob = (t + " " + href).lower()
        if not re.search(r"ehcvm|consomm|dépense|depense|ménage|menage|budget|pauvre|elep|ecam|enquete|enquête", blob):
            continue
        key = href[:180]
        if key in seen:
            continue
        seen.add(key)
        print(t[:120], "=>", href[:200])
        n += 1
        if n >= 20:
            break
    print("shown", n)
