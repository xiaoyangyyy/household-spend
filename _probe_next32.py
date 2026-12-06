# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_ki.pdf")
for index in range(7, 16):
    text = reader.pages[index].extract_text() or ""
    print(f"\n===== {index + 1} =====")
    print(text[:1500])
