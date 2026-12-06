# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\gh_glss_news.html").read_text(encoding="utf-8", errors="replace")
print("len", len(html))
for needle in ("GLSS", "Living", "pdf", "fileUrl", "cedi", "expenditure"):
    print(needle, html.lower().count(needle.lower()))
# pull readable title-like strings from the flight payload
parts = re.findall(r'"title":"([^"]{5,160})"', html)
print("titles", len(parts))
for item in parts[:40]:
    print(item[:160])
parts = re.findall(r'"fileUrl":"([^"]+)"', html)
print("files", len(parts))
for item in parts[:20]:
    print(item[:200])
