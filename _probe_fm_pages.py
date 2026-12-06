# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\fm_poverty2013.pdf")
for index in range(15, len(reader.pages)):
    print("PAGE", index + 1, flush=True)
    print(reader.pages[index].extract_text() or "", flush=True)
    print("====", flush=True)
