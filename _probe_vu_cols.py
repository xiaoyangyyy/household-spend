# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
page = reader.pages[146]
plain = page.extract_text() or ""
layout = page.extract_text(extraction_mode="layout") or ""
num = re.compile(r"\d{1,3}(?:,\d{3})+")
print("plain", len(num.findall(plain)), "layout", len(num.findall(layout)), flush=True)
for line in layout.splitlines():
    if "Purchases" in line and "Item" in line:
        print("HEADER LEN", len(line), flush=True)
        print(line, flush=True)
        ruler = "".join(str(i % 10) for i in range(len(line)))
        print(ruler, flush=True)
    if "Major Group 1" in line:
        print("FOOD LEN", len(line), flush=True)
        print(line, flush=True)
        print("".join(str(i % 10) for i in range(len(line))), flush=True)
    if "Apples" in line:
        print("APPLES", flush=True)
        print(line, flush=True)
        print("".join(str(i % 10) for i in range(len(line))), flush=True)
