# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies2009.pdf")
indexes = [137, 139, 140, 141, 142, 144, 145]
out = open(r"D:\555\household-spend\_probe\na_2009_ch9.txt", "w", encoding="utf-8", newline="\n")
for index in indexes:
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    print(index + 1, " ".join(text.split())[:110], flush=True)
out.close()
