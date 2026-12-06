# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 9.1.1" in text or "Table 10.1.1" in text or "28 544" in text and "Table" in text:
        print(index + 1, " ".join(text.split())[:140], flush=True)
