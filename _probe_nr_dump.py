# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_hies2025.pdf")
out = open(r"D:\555\household-spend\_probe\nr_exp.txt", "w", encoding="utf-8")
for index in range(19, 36):
    out.write(f"\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
