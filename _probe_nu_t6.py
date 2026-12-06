# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2016.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 6:" in text and "...." not in text and "NZD" in text:
        print("PAGE", index + 1, flush=True)
        print(text[:2200], flush=True)
        print("====", flush=True)
        break
