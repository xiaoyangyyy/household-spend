# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
layout = reader.pages[18].extract_text(extraction_mode="layout") or ""
num = re.compile(r"\d{1,3}(?:,\d{3})+")
for line in layout.splitlines():
    found = list(num.finditer(line))
    if len(found) < 2:
        continue
    if not any(word in line for word in ("Food", "Housing", "Health", "Total", "Cash")):
        continue
    print("ENDS", [match.end() for match in found], [match.group() for match in found], flush=True)
    print(re.sub(r"\s+", " ", line)[:80], flush=True)
