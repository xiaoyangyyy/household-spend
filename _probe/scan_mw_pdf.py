# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mw_ihs6.pdf")
print("pages", len(reader.pages), flush=True)
out = open(r"D:\555\household-spend\_probe\mw_exp.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "expend" in low or "consumption" in low or "kwacha" in low or "food share" in low:
        print("HIT", index + 1, " ".join(text.split())[:140], flush=True)
        out.write(f"\n\n===== PAGE {index + 1} =====\n")
        out.write(text)
out.close()
print("done", flush=True)
