# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\np_nlss.pdf")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 11." in text or "TABLE 11." in text or "Box 11." in text:
        print("=== pdf page", i + 1, "chars", len(text), flush=True)
        print(text[:4000])
        print()
