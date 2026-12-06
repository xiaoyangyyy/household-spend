# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
for index in (163,):
    print("PAGE", index, flush=True)
    text = reader.pages[index].extract_text() or ""
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if line:
            print(repr(line), flush=True)
