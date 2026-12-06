# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies.pdf")
out = open(r"D:\555\household-spend\_probe\na_ch10.txt", "w", encoding="utf-8", newline="\n")
for index in range(94, 112):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    print(index + 1, len(text), " ".join(text.split())[:120], flush=True)
out.close()
