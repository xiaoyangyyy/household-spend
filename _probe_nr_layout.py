# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
layout = reader.pages[18].extract_text(extraction_mode="layout") or ""
for line in layout.splitlines():
    if "Food and non-alcoholic" in line or "Table 7" in line or ("Cash" in line and "Home" in line):
        print(len(line), flush=True)
        print(line, flush=True)
        print("---", flush=True)
