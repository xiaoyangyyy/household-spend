# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ne_indicateurs.pdf")
keys = ("TABLEAU 61", "TABLEAU 100", "TABLEAU 101", "TABLEAU 132", "TABLEAU 133", "9.2.1")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    hits = [key for key in keys if key in text]
    if hits:
        print(index + 1, hits, flush=True)
