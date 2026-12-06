# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ml_emop2025.pdf")
keys = (
    "Tableau 1.1", "Tableau 1.2", "Tableau 1.3", "Tableau 1.7", "Tableau 1.8",
    "Tableau A3 1", "Tableau A3 15", "Tableau A3 19", "Tableau A4 1", "Tableau A4 2",
)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    hits = [key for key in keys if key in text]
    if hits:
        print(index + 1, hits, flush=True)
