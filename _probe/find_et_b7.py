# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\et_hice2011.pdf")
out = open(r"D:\555\household-spend\_probe\et_b7.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table B7" in text or "EXPENDITURE TYPE" in text.upper() or "Expenditure Type" in text:
        print("HIT", index + 1, flush=True)
        out.write(f"\n\n===== PAGE {index + 1} =====\n")
        out.write(text)
out.close()
print("done", flush=True)
