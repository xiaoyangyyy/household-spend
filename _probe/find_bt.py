# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bt_blss2022.pdf")
# survey page 101 is PDF page 124 (1-based), index 123
# find pages containing A5.1, A6.4, Table 5.8
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table A5.1" in text or "Table A6.4" in text or "Table A6.5" in text or "Table 5.8" in text or "Table 5.9" in text:
        print("HIT", index + 1, text[:80].replace("\n", " "))
