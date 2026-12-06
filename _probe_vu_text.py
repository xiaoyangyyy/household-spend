# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(Path(r"D:\555\household-spend\_probe\vu_income_exp.pdf"))
out = Path(r"D:\555\household-spend\_probe\vu_income_exp.txt")
parts = []
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    parts.append(f"\n--- page {index} ---\n")
    parts.append(text)
out.write_text("".join(parts), encoding="utf-8")
print("chars", out.stat().st_size, flush=True)
