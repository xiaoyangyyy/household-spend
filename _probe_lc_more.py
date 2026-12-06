# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\lc_slc2016.pdf")
keys = ("coicop", "food expenditure", "household expenditure", "consumption expenditure", "budget")
for index, page in enumerate(reader.pages):
    text = (page.extract_text() or "").lower()
    hits = [key for key in keys if key in text]
    if hits and index not in (6, 67, 68, 85):
        print(index, hits, flush=True)
