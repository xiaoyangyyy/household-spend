# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2020.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    compact = text.replace(" ", "")
    if "A.1" in text and "Food" in text and index > 50:
        print(index + 1, " ".join(text.split())[:130], flush=True)
    elif "Annex" in text and index > 50:
        print("ann", index + 1, " ".join(text.split())[:100], flush=True)
