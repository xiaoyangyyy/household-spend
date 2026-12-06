# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bw_hies2002.pdf")
out = open(r"D:\555\household-spend\_probe\bw_pages.txt", "w", encoding="utf-8")
for index in (32, 33, 34, 66, 67, 81, 82, 101, 102, 103, 104, 116, 117):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\nPAGE {index}\n{text}\n====\n")
out.close()
print("wrote", flush=True)
