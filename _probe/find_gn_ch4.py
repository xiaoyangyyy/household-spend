# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
want = ("Tableau 4.1", "Tableau 4.23", "Tableau 4.32", "Tableau 6.", "Dépense en santé", "Dépense en logement")
seen = set()
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for key in want:
        if key in text and key not in seen:
            print(key, index + 1, flush=True)
            seen.add(key)
    if len(seen) == len(want):
        break
print("done", flush=True)
