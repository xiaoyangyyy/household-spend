# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
text = reader.pages[146].extract_text(extraction_mode="layout") or ""
print(text[:2500], flush=True)
