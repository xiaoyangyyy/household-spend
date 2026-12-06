# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2016.pdf")
out = open(r"D:\555\household-spend\_probe\nu_exp.txt", "w", encoding="utf-8")
for index in range(23, 45):
    out.write(f"\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
