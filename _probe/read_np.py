# -*- coding: utf-8 -*-
from pypdf import PdfReader

path = r"D:\555\household-spend\_probe\np_nlss.pdf"
reader = PdfReader(path)
print("pages", len(reader.pages), flush=True)
for i in range(min(3, len(reader.pages))):
    text = reader.pages[i].extract_text() or ""
    print("--- page", i + 1, flush=True)
    print(text[:1500])
keys = ("expenditure", "consumption", "खर्च", "खपत", "COICOP", "Food")
hits = []
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if any(k.lower() in low for k in keys):
        hits.append(i + 1)
print("hit pages", hits[:80], "count", len(hits), flush=True)
