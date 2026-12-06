# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ly_hies2022.pdf")
print("pages", len(reader.pages), flush=True)
for index in range(min(6, len(reader.pages))):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, flush=True)
    print(" ".join(text.split())[:500], flush=True)
