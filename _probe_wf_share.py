# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\wf_vol1.pdf")
for index, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    if "Tableau 1" in text or "29,0" in text or "29.0" in text:
        print("PAGE", index)
        for line in text.splitlines():
            if "Tableau" in line or "Alimentation" in line or "Alcool" in line or "Q1" in line or "Total" in line or "Ensemble" in line:
                print(repr(line[:180]))
