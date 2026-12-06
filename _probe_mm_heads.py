# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_hies2012.pdf")
keys = ("yangon", "mandalay", "shan", "union", "urban", "rural", "kachin", "kayah", "kayin", "chin", "sagaing", "tanintharyi", "bago", "magway", "mon", "rakhine", "ayeyarwady", "nay pyi", "state", "region")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    hits = [key for key in keys if key in low]
    print(index + 1, "chars", len(text), hits, flush=True)
    print(text[:400].replace("\n", " | "), flush=True)
    print("---", flush=True)
