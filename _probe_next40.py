# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2025.pdf")
parts = []
for index in range(21, 30):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n===== PDF {index + 1} chars {len(text)} =====\n{text}")
Path(r"D:\555\household-spend\_probe\sb2025_exp.txt").write_text("".join(parts), encoding="utf-8")
print("chars", sum(len(p) for p in parts), flush=True)
