# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sn_ehcvm.pdf")
out = open(r"D:\555\household-spend\_probe\sn_exp.txt", "w", encoding="utf-8", newline="\n")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Dépenses annuelles moyennes" in text or "Tableau III-3" in text or "dépenses de consommation par poste" in text or "Tableau IV-8" in text:
        print("HIT", index + 1, flush=True)
        out.write(f"\n\n===== PAGE {index + 1} =====\n")
        out.write(text)
out.close()
print("done", flush=True)
