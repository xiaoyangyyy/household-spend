# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
for index in (27, 28, 29):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, flush=True)
    print(text[:2000], flush=True)
    print("====", flush=True)
