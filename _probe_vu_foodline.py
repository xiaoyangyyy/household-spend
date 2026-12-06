# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
layout = reader.pages[146].extract_text(extraction_mode="layout") or ""
for raw in layout.splitlines():
    if "Food" in raw or ("Purchases" in raw and "Vanuatu" in raw):
        print("LEN", len(raw), flush=True)
        print(repr(raw[:120]), flush=True)
        print("---", flush=True)
