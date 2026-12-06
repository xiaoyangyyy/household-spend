# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2015_se.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Expenditures on Education" in text or "expenditure on education" in text.lower():
        print(index + 1, " ".join(text.split())[:150], flush=True)
