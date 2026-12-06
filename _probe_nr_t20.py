# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 20:" in text and "...." not in text:
        print("PAGE", index + 1, flush=True)
        print(text[:1800], flush=True)
        print("====", flush=True)
        break
