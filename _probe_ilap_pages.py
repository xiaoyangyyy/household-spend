# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gw_ilap2010.pdf")
parts = []
for index in range(12, 17):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n===== {index + 1} =====\n{text}")
Path(r"D:\555\household-spend\_probe\gw_ilap_p13.txt").write_text("".join(parts), encoding="utf-8")
print("wrote", flush=True)
