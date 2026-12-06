# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\zm_lcms2015.pdf")
needle = re.compile(r"expend|consump|food", re.I)
for index, page in enumerate(reader.pages):
    if index > 20 and index < 70:
        continue
    text = page.extract_text() or ""
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if needle.search(line) and len(line) < 170 and re.search(r"table|chapter|average|percent", line, re.I):
            print(index, line, flush=True)
