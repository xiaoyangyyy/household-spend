# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bm_hes2013.pdf")
for index in range(13, 28):
    text = reader.pages[index].extract_text() or ""
    head = " ".join(text.split())[:180]
    print("PAGE", index + 1, head, flush=True)
    if "Table 2" in text or "Table 3" in text or "Table 4" in text:
        print(text[:2000], flush=True)
        print("====", flush=True)
