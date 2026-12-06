# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
layout = reader.pages[146].extract_text(extraction_mode="layout") or ""
num = re.compile(r"\d{1,3}(?:,\d{3})+")
shown = 0
for line in layout.splitlines():
    if not num.search(line):
        continue
    if "Food" not in line and "Apples" not in line and "Bananas" not in line and "Mangoes" not in line:
        continue
    print(line.strip()[:70], flush=True)
    for match in num.finditer(line):
        print("  end", match.end(), match.group(), flush=True)
    shown += 1
