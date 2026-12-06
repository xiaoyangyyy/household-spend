# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\kh_cses2023.pdf")
print("pages", len(reader.pages), flush=True)
info = reader.metadata
if info:
    print("title", info.title)
    print("author", info.author)
for index, page in enumerate(reader.pages[:25]):
    text = page.extract_text() or ""
    if "expenditure" in text.lower() or "consumption" in text.lower() or "contents" in text.lower():
        print("\n===== PAGE", index + 1, "=====")
        print(text[:1800])
