# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2020.pdf")
out = open(r"D:\555\household-spend\_probe\gm_annex.txt", "w", encoding="utf-8", newline="\n")
for index in range(68, len(reader.pages)):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    print(index + 1, " ".join(text.split())[:120], flush=True)
out.close()
