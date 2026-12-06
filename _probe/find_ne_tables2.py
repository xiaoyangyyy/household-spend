# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ne_indicateurs.pdf")
keys = (
    "DEPENSES MOYENNES",
    "COEFFICIENTS BUDGETAIRES",
    "PART DES DEPENSES ALIMENTAIRES",
    "PART DES GROUPES",
    "PART DES DEPENSES NON",
    "dépenses moyennes",
    "Dépenses moyennes",
)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    hits = [key for key in keys if key in text]
    if hits:
        print(index + 1, hits, flush=True)
