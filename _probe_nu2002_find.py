# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2002.pdf")
hits = 0
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for line in text.splitlines():
        low = " ".join(line.split()).lower()
        if "expenditure" in low and ("table" in low or low.startswith("e") or "total" in low):
            print(index + 1, " ".join(line.split())[:170], flush=True)
            hits += 1
            if hits >= 30:
                raise SystemExit
print("hits", hits, flush=True)
