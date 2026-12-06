# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2003.pdf")
out = open(r"D:\555\household-spend\_probe\na_2003_ch8.txt", "w", encoding="utf-8", newline="\n")
for index in (107, 108, 109, 110, 114):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
out.close()
print("wrote", flush=True)
