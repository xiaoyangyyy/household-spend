# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_ki.pdf")
for index in range(8, 20):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, flush=True)
    for line in text.splitlines():
        line = line.strip()
        if line.lower().startswith("table") or "consumption" in line.lower() or "food" in line.lower():
            print(" ", line[:180], flush=True)
