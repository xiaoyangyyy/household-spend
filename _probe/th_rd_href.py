# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\th_ses.html").read_text(encoding="utf-8", errors="replace")
for match in re.finditer(r".{0,200}data-subcode=\"rD\".{0,200}", html):
    print(match.group(0).replace("\n", " ")[:400])
    print("---")
