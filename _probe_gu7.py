# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gu_cpi2026.pdf")
out = []
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    out.append(f"\n===== PAGE {index + 1} =====\n{text}")
Path(r"D:\555\household-spend\_probe\gu_cpi2026.txt").write_text("".join(out), encoding="utf-8")
print("pages", len(reader.pages), "chars", sum(len(x) for x in out))
