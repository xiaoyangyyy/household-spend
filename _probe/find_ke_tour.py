# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ke_kihbs.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    compact = text.replace(" ", "")
    if "10.7" in compact or "DomesticTourism" in compact or "domestictourism" in compact.lower():
        print(index + 1, " ".join(text.split())[:160], flush=True)
