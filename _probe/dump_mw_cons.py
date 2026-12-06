# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mw_poverty.pdf")
out = open(r"D:\555\household-spend\_probe\mw_cons_pages.txt", "w", encoding="utf-8", newline="\n")
for index in (30, 31, 36, 37, 38):
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(reader.pages[index].extract_text() or "")
out.close()
print("wrote", flush=True)
