# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
keys = ("expenditure", "consumption", "food item", "non-food", "COICOP")
for i, page in enumerate(reader.pages[:20]):
    text = page.extract_text() or ""
    if "Table " not in text:
        continue
    print("--- pdf", i + 1, flush=True)
    for line in text.splitlines():
        low = line.lower()
        if "table " in low and any(k in low for k in keys):
            print(line.strip())
