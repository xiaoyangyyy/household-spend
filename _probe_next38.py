# -*- coding: utf-8 -*-
from pypdf import PdfReader

path = r"D:\555\household-spend\_probe\sb_hies2025.pdf"
reader = PdfReader(path)
print("pages", len(reader.pages), flush=True)
for index in (0, 1, 2, 3, 4, 5, 8, 12):
    if index >= len(reader.pages):
        continue
    text = reader.pages[index].extract_text() or ""
    print(f"\n===== {index + 1} chars {len(text)} =====")
    print(text[:700])
