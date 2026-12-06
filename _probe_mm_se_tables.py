# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_mlcs2017_se1.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 9-3" in text or "Table 3-3" in text or "Average consumption and income" in text:
        print("HIT", index + 1, flush=True)
        print(text[:1800], flush=True)
        print("====", flush=True)
