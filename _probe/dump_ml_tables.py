# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ml_emop2025.pdf")
out = open(r"D:\555\household-spend\_probe\ml_tables.txt", "w", encoding="utf-8", newline="\n")
for index in list(range(30, 42)) + list(range(95, 111)):
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
