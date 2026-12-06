# -*- coding: utf-8 -*-
from pypdf import PdfReader
reader = PdfReader(r"D:\555\household-spend\_probe\bw_hies2002.pdf")
for index in (0, 1, 13, 105):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index, flush=True)
    print(text[:1500], flush=True)
    print("====", flush=True)
