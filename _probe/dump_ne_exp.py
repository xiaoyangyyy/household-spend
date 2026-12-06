# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ne_indicateurs.pdf")
out = open(r"D:\555\household-spend\_probe\ne_exp.txt", "w", encoding="utf-8", newline="\n")
for index in list(range(90, 100)) + list(range(140, 160)):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    if any(word in text.lower() for word in ("dépense", "depense", "aliment", "budget")):
        print(index + 1, " ".join(text.split())[:140], flush=True)
out.close()
print("wrote", flush=True)
