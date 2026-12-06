# -*- coding: utf-8 -*-
import re
from collections import Counter
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
num = re.compile(r"\d{1,3}(?:,\d{3})+")
ends = Counter()
for index in range(146, 168):
    layout = reader.pages[index].extract_text(extraction_mode="layout") or ""
    for line in layout.splitlines():
        for match in num.finditer(line):
            ends[match.end() % 1000] += 1
for end, count in sorted(ends.items()):
    if count >= 3:
        print(end, count, flush=True)
