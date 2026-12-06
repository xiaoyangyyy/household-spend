# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2002.pdf")
for index in (1, 2, 8, 9, 10, 11):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, "chars", len(text), flush=True)
    print(text[:700], flush=True)
    print("====", flush=True)
