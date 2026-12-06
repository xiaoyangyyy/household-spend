# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2025.pdf")
for index in (5, 6, 7):
    text = reader.pages[index].extract_text() or ""
    print(f"\n===== {index + 1} =====")
    print(text)
