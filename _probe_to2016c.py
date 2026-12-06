# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
parts = []
for index in list(range(27, 42)) + list(range(100, 106)):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n===== PDF {index + 1} =====\n{text}")
Path(r"D:\555\household-spend\_probe\to2016_sample.txt").write_text("".join(parts), encoding="utf-8")
print("chars", sum(len(p) for p in parts))
