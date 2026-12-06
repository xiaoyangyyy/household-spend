# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2021.pdf")
chunks = []
for index in range(51, 62):
    text = reader.pages[index].extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text}")
path = r"D:\555\household-spend\_probe\to2021_comp.txt"
open(path, "w", encoding="utf-8").write("".join(chunks))
print("pages", len(reader.pages), "chars", sum(len(c) for c in chunks), flush=True)
