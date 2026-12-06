# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\na_nhies.pdf")
out = open(r"D:\555\household-spend\_probe\na_ch10.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 10.1.1" in text or "Table 11.1.1" in text or "Annual consumption by region" in text:
        print(index + 1, " ".join(text.split())[:140], flush=True)
        if index >= 80:
            out.write(f"\n\n===== PAGE {index + 1} =====\n")
            out.write(text)
out.close()
