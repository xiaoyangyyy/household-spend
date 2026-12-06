# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
for i in range(111, 140):
    text = reader.pages[i].extract_text() or ""
    head = " ".join(text.split())[:180]
    print(i + 1, head[:160], flush=True)
