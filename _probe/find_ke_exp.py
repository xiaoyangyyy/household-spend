# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ke_kihbs.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 10.7" in text or "Domestic Tourism" in text and "Expenditure" in text:
        head = " ".join(text.split())[:140]
        if "Table 10" in text or "KSh" in text or "expenditure" in text.lower():
            print(index + 1, head, flush=True)
