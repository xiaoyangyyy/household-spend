# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\dz_consfinal.pdf")
parts = []
for index, page in enumerate(reader.pages, start=1):
    if index < 23:
        continue
    text = page.extract_text() or ""
    parts.append(f"\n===== PAGE {index} =====\n{text}")
Path(r"D:\555\household-spend\_probe\dz_consfinal_p23.txt").write_text("".join(parts), encoding="utf-8")
print("chars", sum(len(p) for p in parts))
