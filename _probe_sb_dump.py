# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2013.pdf")
out = Path(r"D:\555\household-spend\_probe\sb_2013_tables.txt")
parts = []
for index in (39, 40, 41, 42, 55, 56):
    parts.append(f"\n===== PAGE {index + 1} =====\n")
    parts.append(reader.pages[index].extract_text() or "")
out.write_text("".join(parts), encoding="utf-8")
print("wrote", out.stat().st_size, flush=True)
