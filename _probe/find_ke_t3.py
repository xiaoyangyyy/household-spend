# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ke_well.pdf")
out = open(r"D:\555\household-spend\_probe\ke_ch3.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 3.1" in text or "Table 3.2" in text or "Table 4.8" in text or "Food Expenditure" in text:
        print(index + 1, " ".join(text.split())[:120], flush=True)
        if 30 <= index <= 70:
            out.write(f"\n\n===== PAGE {index + 1} =====\n")
            out.write(text)
out.close()
