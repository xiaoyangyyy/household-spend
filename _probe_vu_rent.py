# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
layout = reader.pages[153].extract_text(extraction_mode="layout") or ""
for raw in layout.splitlines():
    if any(word in raw for word in ("Rent", "insurance", "Housing", "Imputed")):
        print(repr(raw[:110]), flush=True)
