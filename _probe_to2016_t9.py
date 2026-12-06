# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
for index in range(0, 5):
    text = " ".join((reader.pages[index].extract_text() or "").split())
    print("PAGE", index + 1, text[:400], flush=True)
print("----", flush=True)
print(reader.pages[26].extract_text()[:2200], flush=True)
