# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gd_lc_2021.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "2.3" in text and ("onsumption" in text or "Table" in text):
        print(f"\n===== {index + 1} =====")
        print(text[:1600])
