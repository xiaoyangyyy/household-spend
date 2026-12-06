# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ky_hbs2023.pdf")
chunks = []
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table" in text or "CI$" in text or "KYD" in text or "%" in text:
        chunks.append(f"\n===== {index} =====\n{text[:2500]}")
path = r"D:\555\household-spend\_probe\ky_tables.txt"
open(path, "w", encoding="utf-8").write("".join(chunks))
print("chars", sum(len(c) for c in chunks), "pages", len(chunks), flush=True)
