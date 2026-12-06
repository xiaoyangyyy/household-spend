# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2015_se.pdf")
out = open(r"D:\555\household-spend\_probe\gm_2015_se_toc.txt", "w", encoding="utf-8", newline="\n")
for index in range(2, 10):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
out.close()
print("wrote", flush=True)
