# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 2-11" in text and "...." not in text and any(ch.isdigit() for ch in text):
        if "Chapter 2" in text and "Income percentile" in text:
            continue
        print("Q", index + 1, flush=True)
        print(text[:1600], flush=True)
        print("====", flush=True)
        break
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Annex 2" in text and "...." not in text and "expenditure item" in text.lower():
        print("A", index + 1, flush=True)
        print(text[:1600], flush=True)
        print("====", flush=True)
        break
