# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bf_agregat.pdf")
out = open(r"D:\555\household-spend\_probe\bf_tables.txt", "w", encoding="utf-8", newline="\n")
for index in list(range(8, 12)) + list(range(24, 35)):
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
