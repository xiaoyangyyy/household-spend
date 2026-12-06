# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
for index, page in enumerate(reader.pages[14:45]):
    text = page.extract_text() or ""
    low = text.lower()
    if "vatu" in low or " vt" in low:
        for line in text.splitlines():
            if "vatu" in line.lower() or " VT" in line:
                print(index + 15, " ".join(line.split())[:160], flush=True)
                break
