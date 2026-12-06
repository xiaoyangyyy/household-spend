# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_se1.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "9-3" in text or "adult equivalent" in low or "average consumption" in low:
        print("HIT", index + 1, flush=True)
        for line in text.splitlines():
            line = " ".join(line.split())
            if line and any(key in line.lower() for key in ("9-3", "consumption", "income", "kyat", "union", "urban", "poor", "adult")):
                print(" ", line[:180], flush=True)
        print("====", flush=True)
