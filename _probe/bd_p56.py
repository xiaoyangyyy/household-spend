# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
out = open(r"D:\555\household-spend\_probe\bd_t21.txt", "w", encoding="utf-8")
for i in range(55, 64):
    text = reader.pages[i].extract_text() or ""
    out.write(f"\n===== PDF {i+1} =====\n")
    out.write(text)
    out.write("\n")
out.close()
print("wrote", flush=True)
