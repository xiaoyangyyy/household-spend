# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2025.pdf")
needles = ("Table 17", "Table 18", "Table 19", "Table 20", "Table 21", "Table 22", "Table 23")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if any(needle in text for needle in needles):
        print("PAGE", index + 1, flush=True)
        print(text[:2800], flush=True)
        print("====", flush=True)
