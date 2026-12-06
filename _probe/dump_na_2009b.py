# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
out = open(r"D:\555\household-spend\_probe\na_2009_ch10.txt", "w", encoding="utf-8", newline="\n")
for index in range(157, 166):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    print(index + 1, " ".join(text.split())[:100], flush=True)
out.close()
