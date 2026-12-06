# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bf_agregat.pdf")
print("pages", len(reader.pages), flush=True)
out = open(r"D:\555\household-spend\_probe\bf_agregat.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    print(index + 1, " ".join(text.split())[:160], flush=True)
out.close()
