# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\lc_slc2016.pdf")
print("pages", len(reader.pages), flush=True)
# cover
print((reader.pages[0].extract_text() or "")[:900], flush=True)
hits = []
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 4.8" in text or "Per Capita Consumption" in text:
        hits.append(index)
print("hits", hits[:12], flush=True)
if hits:
    text = reader.pages[hits[0]].extract_text() or ""
    open(r"D:\555\household-spend\_probe\lc_t48.txt", "w", encoding="utf-8").write(text)
    if len(hits) > 1:
        text2 = reader.pages[hits[1]].extract_text() or ""
        open(r"D:\555\household-spend\_probe\lc_t48b.txt", "w", encoding="utf-8").write(text2)
