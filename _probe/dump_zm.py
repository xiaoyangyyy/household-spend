# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\zm_lcms2015.pdf")
out = open(r"D:\555\household-spend\_probe\zm_ch11.txt", "w", encoding="utf-8")
for index in range(103, 114):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\nPAGE {index}\n{text}\n")
out.close()
print("wrote", flush=True)
