# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mg_epm.pdf")
keys = ("7.1 NIVEAU DE CONSOMMATION", "Tableau 7.", "TABLEAU 7")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "7.1 NIVEAU" in text or "Tableau 7.1" in text or "Tableau 7.2" in text:
        print(index + 1, "hit", flush=True)
