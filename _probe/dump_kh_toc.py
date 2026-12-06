# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\kh_cses2023.pdf")
out = open(r"D:\555\household-spend\_probe\kh_toc.txt", "w", encoding="utf-8", newline="\n")
for index in range(6, 12):
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
