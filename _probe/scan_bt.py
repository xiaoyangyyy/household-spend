# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bt_blss2022.pdf")
print("pages", len(reader.pages), flush=True)
info = reader.metadata
if info:
    print("title", info.title)
    print("author", info.author)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "expenditure" in low or "consumption" in low:
        first = " ".join(text.split())[:180]
        print(index + 1, first, flush=True)
