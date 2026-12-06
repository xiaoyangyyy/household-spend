# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\tl_hies2011.pdf")
chunks = []
for index in (22, 44, 60, 64):
    text = reader.pages[index].extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text[:2800]}")
open(r"D:\555\household-spend\_probe\tl_detail.txt", "w", encoding="utf-8").write("".join(chunks))
print("ok", flush=True)
