# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\gh_surveys.html").read_text(encoding="utf-8", errors="replace")
for needle in ("AHIES", "GLSS7", "GLSS 7", "Income and Expenditure", "fileUrl"):
    print(needle, html.lower().count(needle.lower()))
for match in re.finditer(r"\{[^{}]{0,500}(?:AHIES|GLSS)[^{}]{0,500}\}", html):
    text = match.group(0).replace("\\", "")
    print(text[:700])
    print("---")
