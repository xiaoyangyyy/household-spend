# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\wf_vol4.pdf")
text = reader.pages[12].extract_text(extraction_mode="layout") or ""
index = text.find("4_2")
if index < 0:
    index = text.lower().find("sexe")
print("index", index, "len", len(text))
print(text[index:index + 1800] if index >= 0 else text[-800:])
