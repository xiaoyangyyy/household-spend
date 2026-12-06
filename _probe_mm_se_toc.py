# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_se1.pdf")
print("pages", len(reader.pages), flush=True)
for index in range(0, 18):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, flush=True)
    for line in text.splitlines():
        line = " ".join(line.split())
        if not line:
            continue
        low = line.lower()
        if low.startswith("table") or "expend" in low or "consumption" in low or "food" in low:
            print(" ", line[:190], flush=True)
