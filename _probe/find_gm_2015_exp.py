# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2015.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Food purchases" in text or "Mean monthly" in text or "consumption expenditure" in text.lower() and "Table" in text:
        head = " ".join(text.split())[:130]
        if "Food purchases" in text or "Mean Monthly" in text or "Mean monthly" in text:
            print(index + 1, head, flush=True)
