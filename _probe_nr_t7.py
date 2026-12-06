# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 7:" in text and "...." not in text and "AUD" in text:
        print("PAGE", index + 1, flush=True)
        print(text[:2500], flush=True)
        break
