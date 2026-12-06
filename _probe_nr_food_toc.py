# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nr_food2025.pdf")
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:400], flush=True)
for index, page in enumerate(reader.pages[:8]):
    text = page.extract_text() or ""
    for line in text.splitlines():
        low = line.lower()
        if any(key in low for key in ("table", "expend", "aud", "kcal", "gram")):
            print(index + 1, " ".join(line.split())[:170], flush=True)
