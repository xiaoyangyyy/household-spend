# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
out = open(r"D:\555\household-spend\_probe\gn_ch4.txt", "w", encoding="utf-8", newline="\n")
for index in range(96, 140):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    if "Tableau 4." in text:
        print(index + 1, " ".join(text.split())[:130], flush=True)
out.close()
