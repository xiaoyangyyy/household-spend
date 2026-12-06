# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 8:" in text and "Average" in text and "TOP" in text and "List of" not in text and "xiii" not in text:
        print("PAGE", index + 1, flush=True)
        print(text[:2500], flush=True)
        print("====", flush=True)
        break
