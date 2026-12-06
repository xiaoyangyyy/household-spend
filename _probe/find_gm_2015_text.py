# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2015.pdf")
hits = 0
empty = 0
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if len(text.strip()) < 40:
        empty += 1
        continue
    low = text.lower()
    if "gmd" in low or "dalasi" in low or "expend" in low or "consum" in low:
        print(index + 1, " ".join(text.split())[:120], flush=True)
        hits += 1
        if hits >= 15:
            break
print("empty", empty, "shown", hits, flush=True)
