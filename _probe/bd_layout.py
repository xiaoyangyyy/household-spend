# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
text = reader.pages[111].extract_text(extraction_mode="layout") or ""
print(text[:3500])
