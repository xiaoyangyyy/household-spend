# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\dz_enq2011.pdf")
out = open(r"D:\555\household-spend\_probe\dz_enq2011.txt", "w", encoding="utf-8")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    out.write(f"\nPAGE {index}\n{text}\n")
out.close()
print("pages", len(reader.pages), flush=True)
