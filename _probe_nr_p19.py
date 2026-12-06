# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
text = reader.pages[18].extract_text() or ""
print(text[-2200:], flush=True)
