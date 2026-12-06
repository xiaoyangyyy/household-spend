# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gw_condicao.pdf")
for index in (21, 91, 93, 99):
    text = reader.pages[index].extract_text() or ""
    print("====", index + 1, flush=True)
    for line in text.splitlines():
        if any(key in line.lower() for key in ("despesa", "consumo", "fcfa", "aliment")):
            print(line.strip()[:200], flush=True)

html = open(r"D:\555\household-spend\_probe_mm_db.py", encoding="utf-8").read()
print("saved probe only", flush=True)
