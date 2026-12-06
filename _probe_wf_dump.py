# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

reader = PdfReader(r"D:\555\household-spend\_probe\wf_vol4.pdf")
out = Path(r"D:\555\household-spend\_probe\wf_vol4_text.txt")
parts = []
for index, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    parts.append(f"\n===== PAGE {index} =====\n{text}")
out.write_text("".join(parts), encoding="utf-8")
print("wrote", out.stat().st_size, flush=True)
