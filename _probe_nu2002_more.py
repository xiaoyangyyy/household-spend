# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2002.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "5.1 Total annual expenditure" in text:
        continue
    low = text.lower()
    if "food" in low and ("amount" in low or "nz$" in low or "total annual" in low) and index > 40:
        print(index + 1, " ".join(text.split())[:180], flush=True)
