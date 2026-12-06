# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
layout = reader.pages[146].extract_text(extraction_mode="layout") or ""
num = re.compile(r"\d{1,3}(?:,\d{3})+")
for line in layout.splitlines():
    if "Major Group 1" in line or "Apples" in line or ("Purchases" in line and "Item" in line):
        print("LINE", flush=True)
        for match in num.finditer(line):
            print(" ", match.start(), match.group(), flush=True)
        for word in ("Purchases", "Home produced", "Gifts given", "received", "H’holds", "produced", "Vanuatu"):
            start = 0
            while True:
                at = line.find(word, start)
                if at < 0:
                    break
                print(" ", word, at, flush=True)
                start = at + len(word)
