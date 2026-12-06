# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_ki.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if any(key in low for key in ("expenditure", "consumption", "food share", "kyat")):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        interesting = [line for line in lines if any(key in line.lower() for key in ("table", "expenditure", "consumption", "kyat"))]
        if interesting:
            print("PAGE", index + 1, flush=True)
            for line in interesting[:8]:
                print(" ", line[:170], flush=True)
