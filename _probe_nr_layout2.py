# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
layout = reader.pages[18].extract_text(extraction_mode="layout") or ""
print("chars", len(layout), "lines", len(layout.splitlines()), flush=True)
print(layout[-1800:], flush=True)
