# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sr_hho_2017_2019.pdf")
for index in (16, 17, 30, 80, 120, 180, 220):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, "chars", len(text), flush=True)
    print(text[:900], flush=True)
    print("====", flush=True)
