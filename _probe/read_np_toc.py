# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\np_nlss.pdf")
for i in range(3, 16):
    text = reader.pages[i].extract_text() or ""
    print("--- page", i + 1, flush=True)
    print(text[:2500])
