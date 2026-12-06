# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\tl_hies2011.pdf")
chunks = []
for index in (23, 24, 25, 26, 27, 28, 29, 30):
    text = reader.pages[index].extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text}")
open(r"D:\555\household-spend\_probe\tl_grids.txt", "w", encoding="utf-8").write("".join(chunks))
print(sum(len(c) for c in chunks), flush=True)
