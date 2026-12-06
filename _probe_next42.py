# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gd_cpa_tech.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:6]):
    text = page.extract_text() or ""
    print(f"\n===== {index + 1} {len(text)} =====")
    print(text[:900])
