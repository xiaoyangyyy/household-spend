# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2002.pdf")
for index in range(58, 70):
    print("PAGE", index + 1, flush=True)
    print(reader.pages[index].extract_text() or "", flush=True)
    print("====", flush=True)
