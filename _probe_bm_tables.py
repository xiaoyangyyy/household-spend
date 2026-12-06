# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bm_hes2013.pdf")
needles = ("Table 1A", "Table 1B", "Table A.3", "Table A.4", "Table A.5")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if any(needle in text for needle in needles):
        print("PAGE", index + 1, flush=True)
        print(text[:3500], flush=True)
        print("====", flush=True)
