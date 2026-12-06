# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2003.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 8.1" in text or "15 639" in text or "Annual consumption by region" in text:
        print(index + 1, " ".join(text.split())[:150], flush=True)
