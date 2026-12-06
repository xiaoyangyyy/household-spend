# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\dz_consfinal.pdf")
for index in (22, 23, 24, 25, 26, 27, 28):
    text = reader.pages[index].extract_text() or ""
    print(f"===== {index + 1} {len(text)} =====", flush=True)
    print(text[:1600], flush=True)
