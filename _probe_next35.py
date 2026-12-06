# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_se1.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "kyat" in text.lower() or "Kyat" in text:
        print(f"\n===== {index + 1} =====")
        print(text[:1200])
