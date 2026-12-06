# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bt_blss2022.pdf")
out = open(r"D:\555\household-spend\_probe\bt_toc.txt", "w", encoding="utf-8", newline="\n")
for index in range(7, 16):
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
for index in range(130, 140):
    text = reader.pages[index].extract_text() or ""
    if "A5." in text or "Expenditure" in text or "expenditure" in text:
        out.write(f"\n\n===== PAGE {index + 1} =====\n")
        out.write(text[:1500])
out.close()
print("wrote", flush=True)
