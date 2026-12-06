# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
out = open(r"D:\555\household-spend\_probe\gn_later.txt", "w", encoding="utf-8", newline="\n")
for index in list(range(190, 220)) + list(range(330, 360)):
    text = reader.pages[index].extract_text() or ""
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    out.write(text)
    head = " ".join(text.split())[:140]
    if "Dépense" in text or "dépense" in text or "Tableau" in text:
        print(index + 1, head, flush=True)
out.close()
