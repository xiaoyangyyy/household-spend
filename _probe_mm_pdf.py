# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_hies2012.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:12]):
    text = page.extract_text() or ""
    print(f"--- {index + 1} {len(text)} ---", flush=True)
    print(text[:900].replace("\n", " | "), flush=True)
