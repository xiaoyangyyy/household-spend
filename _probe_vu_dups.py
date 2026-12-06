# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
needles = ("Take-aways", "traditional", "Leisure and recreational")
for index in range(146, 168):
    layout = reader.pages[index].extract_text(extraction_mode="layout") or ""
    for raw in layout.splitlines():
        if any(needle in raw for needle in needles):
            print(index + 1, repr(raw[:150]), flush=True)
