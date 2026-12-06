# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_hies2012.pdf")
for index in range(1, 14):
    lines = [line.strip() for line in (reader.pages[index].extract_text() or "").splitlines() if line.strip()]
    print("PAGE", index + 1, flush=True)
    for line in lines[-8:]:
        print(" ", line[:160], flush=True)
