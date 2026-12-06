# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\st_iof2017.pdf")
parts = []
for index in (14, 15, 51, 52, 53, 54, 55, 56):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n===== {index + 1} =====\n{text}")
Path(r"D:\555\household-spend\_probe\st_ch4.txt").write_text("".join(parts), encoding="utf-8")
print("ok", flush=True)
