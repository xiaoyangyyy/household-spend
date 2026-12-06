# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\st_iof2017.pdf")
print(reader.pages[2].extract_text(), flush=True)
print("---- HITS ----", flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if any(key in low for key in ("despesa média", "despesas médias", "média das despesas", "consumo médio", "estrutura das despesas", "composição da despesa", "dobra")):
        print(index + 1, flush=True)
        for line in text.splitlines():
            if any(key in line.lower() for key in ("despesa", "consumo", "dobra", "std", "aliment")):
                print(" ", line[:180], flush=True)
