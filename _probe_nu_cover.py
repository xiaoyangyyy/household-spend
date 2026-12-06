# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2016.pdf")
for index in range(0, 8):
    text = " ".join((reader.pages[index].extract_text() or "").split())
    if text:
        print(index + 1, text[:280], flush=True)
        print("---", flush=True)
