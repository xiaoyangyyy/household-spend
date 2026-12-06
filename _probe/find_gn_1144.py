# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Tableau 11.44" in text or "Tableau 11.45" in text or "Tableau 11.46" in text:
        print(index + 1, " ".join(text.split())[:140], flush=True)
