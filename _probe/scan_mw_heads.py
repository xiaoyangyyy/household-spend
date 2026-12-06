# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_mw_ihs.html").read_text(encoding="utf-8", errors="replace")
# visible headings and table captions
for match in re.finditer(r"<(h[1-6]|caption|strong)[^>]*>(.*?)</\1>", html, re.I | re.S):
    text = re.sub(r"<[^>]+>", " ", match.group(2))
    text = re.sub(r"\s+", " ", text).strip()
    if re.search(r"expend|consum|food|poverty|kwacha|income|welfare", text, re.I):
        print(match.group(1), text[:180])
print("--- tables", html.lower().count("<table"))
