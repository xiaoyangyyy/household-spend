# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
for index in (146, 153, 167):
    print("PAGE", index + 1, flush=True)
    print(reader.pages[index].extract_text() or "", flush=True)
    print("====", flush=True)
