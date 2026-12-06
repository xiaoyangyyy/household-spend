# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\lc_slc2016.pdf")
chunks = []
for index in (17, 63, 64, 65):
    text = reader.pages[index].extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text}")
open(r"D:\555\household-spend\_probe\lc_food.txt", "w", encoding="utf-8").write("".join(chunks))
print(sum(len(c) for c in chunks), flush=True)
