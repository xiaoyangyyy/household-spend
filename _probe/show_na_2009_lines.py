# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
text = reader.pages[141].extract_text() or ""
for raw in text.splitlines():
    line = " ".join(raw.split())
    if "spouse" in line or "head" in line or "orphan" in line.lower() or "Household" in line:
        print(repr(line))
