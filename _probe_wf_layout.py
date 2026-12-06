# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\wf_vol4.pdf")
page = reader.pages[12]
text = page.extract_text(extraction_mode="layout") or ""
print(text[:2500])
