# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
for index in range(30, len(reader.pages)):
    text = reader.pages[index].extract_text() or ""
    if "Tableau 4.1" in text:
        print(index + 1, " ".join(text.split())[:160], flush=True)
