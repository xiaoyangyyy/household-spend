# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mw_poverty.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "expenditure" in low or "consumption" in low or "kwacha" in low:
        print(index + 1, " ".join(text.split())[:160], flush=True)
