# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
layout = reader.pages[146].extract_text(extraction_mode="layout") or ""
for raw in layout.splitlines():
    if "Purchases" in raw and "Vanuatu" in raw:
        print("holds", "holds" in raw, "Holds", flush=True)
        print(raw[80:], flush=True)
