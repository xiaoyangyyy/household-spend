# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\pg_hies2009.pdf")
print("PG86", flush=True)
print((reader.pages[86].extract_text() or "")[:1400], flush=True)
print("====", flush=True)
reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
for index in range(140, 169):
    text = reader.pages[index].extract_text() or ""
    if "Annex 2" in text or "expenditure item" in text.lower():
        print("VU", index + 1, " ".join(text.split())[:300], flush=True)
