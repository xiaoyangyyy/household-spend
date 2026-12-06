# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\next_et_hh.html").read_text(encoding="utf-8", errors="replace")
for href in re.findall(r'href="([^"]+)"', html):
    if re.search(r"consum|expend|hice|hces|welfare|income", href, re.I):
        print(href)
