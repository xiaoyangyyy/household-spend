# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_uz.html").read_text(encoding="utf-8", errors="replace")
# titles sit in span.inner before a file-date paragraph
titles = re.findall(
    r'class="inner csp-auto-[^"]*">([^<]+)',
    html,
)
print("count", len(titles))
for t in titles:
    print(t.strip())
