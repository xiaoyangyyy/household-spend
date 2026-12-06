# -*- coding: utf-8 -*-
import re
from pathlib import Path

needles = re.compile(
    r"expend|household|consum|budget|living|gasto|hogar|consumo|potroš|domać|ausgaben|konsum|haushalt|ค่าใช้จ่าย|ครัวเรือน|consumo|despesa|spesa|famigl",
    re.I,
)
out = open(r"D:\555\household-spend\_probe\links3.txt", "w", encoding="utf-8")
root = Path(r"D:\555\household-spend\_probe")
for name in ("me_home.html", "ba_home.html", "th_home.html", "pe_home.html", "it_home.html", "at_home.html"):
    text = (root / name).read_text(encoding="utf-8", errors="replace")
    out.write(f"\n== {name} {len(text)} ==\n")
    seen = set()
    for href, body in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', text, re.I | re.S):
        label = re.sub(r"<[^>]+>", " ", body)
        label = re.sub(r"\s+", " ", label).strip()
        if needles.search(label) or needles.search(href):
            key = (label[:90], href[:160])
            if key in seen:
                continue
            seen.add(key)
            out.write(f"{label[:140]} | {href[:200]}\n")
out.close()
print("wrote")
