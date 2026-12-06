# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\gh_glss_news.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r".{0,120}Living.{0,200}", html):
    print(re.sub(r"\s+", " ", match.group(0))[:300])
    print("---")
