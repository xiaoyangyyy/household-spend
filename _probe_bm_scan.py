# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bm_hes2013.pdf")
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:400], flush=True)
for index in range(0, min(12, len(reader.pages))):
    text = reader.pages[index].extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if low.startswith("table") or "expenditure" in low or "consumption" in low:
            print(index + 1, line[:190], flush=True)
