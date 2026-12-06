# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2020.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 13" in text or "Table13" in text.replace(" ", ""):
        print("13", index + 1, " ".join(text.split())[:120], flush=True)
    if "Table 9" in text and "Food" in text:
        print("9", index + 1, " ".join(text.split())[:120], flush=True)
