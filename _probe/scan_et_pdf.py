# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\et_hice2011.pdf")
print("pages", len(reader.pages), flush=True)
info = reader.metadata
if info:
    print("title", info.title)
out = open(r"D:\555\household-spend\_probe\et_toc.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages[:12]):
    text = page.extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
out.close()
print("wrote", flush=True)
