# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\uy_home.html").read_text(encoding="utf-8", errors="replace")
seen = set()
for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
    plain = re.sub(r"<[^>]+>", " ", body)
    plain = re.sub(r"\s+", " ", plain).strip()
    key = plain.casefold()
    if not plain or key in seen:
        continue
    if any(n in key for n in ("hogar", "gasto", "ingreso", "social", "encuesta", "consumo", "presupuesto")):
        seen.add(key)
        print(f"{plain[:90]} | {href[:180]}")
