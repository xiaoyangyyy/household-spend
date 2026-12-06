# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\st_iof2017.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for line in text.splitlines():
        low = line.lower()
        if "despesa média" in low or "consumo anual" in low or "dpc" in low and any(ch.isdigit() for ch in line):
            if len(line.strip()) > 20:
                print(index + 1, line.strip()[:200], flush=True)
