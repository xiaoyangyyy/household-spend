# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\tl_hies2011.pdf")
print("pages", len(reader.pages), flush=True)
chunks = []
for index, page in enumerate(reader.pages[:16]):
    text = page.extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text[:2200]}")
open(r"D:\555\household-spend\_probe\tl_toc.txt", "w", encoding="utf-8").write("".join(chunks))
print("chars", sum(len(c) for c in chunks), flush=True)
