# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if text.startswith("56") or "Table 21:" in text[:400] or "Table 29:" in text[:500] or "Table 90:" in text[:500]:
        print("=== pdf", i + 1, "chars", len(text), flush=True)
        print(text[:2500])
        print()
