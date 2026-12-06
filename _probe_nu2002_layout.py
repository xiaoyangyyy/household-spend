# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2002.pdf")
text = reader.pages[58].extract_text(extraction_mode="layout") or ""
print(text[:2500], flush=True)
