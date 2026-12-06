# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\kh_cses2023.pdf")
out = open(r"D:\555\household-spend\_probe\kh_cons.txt", "w", encoding="utf-8", newline="\n")
for index in range(148, 210):
    text = reader.pages[index].extract_text() or ""
    low = text.lower()
    if "consumption" in low or "expenditure" in low or "table" in low:
        out.write(f"\n\n===== PAGE {index + 1} =====\n")
        out.write(text)
out.close()
print("wrote", flush=True)
