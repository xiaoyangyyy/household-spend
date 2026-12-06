# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(Path(r"D:\555\household-spend\_probe\mv_hies2016_exp.pdf"))
out = Path(r"D:\555\household-spend\_probe\mv_tables.txt")
parts = []
for index in (26, 27, 28, 30, 32, 33, 36, 37, 38, 39, 42):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n--- page {index} ---\n")
    parts.append(text)
out.write_text("".join(parts), encoding="utf-8")
print("chars", out.stat().st_size, flush=True)
