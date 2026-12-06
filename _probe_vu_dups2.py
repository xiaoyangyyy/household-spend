# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
for index in range(146, 168):
    layout = reader.pages[index].extract_text(extraction_mode="layout") or ""
    for raw in layout.splitlines():
        if any(word in raw for word in ("places", "outside", "etc)", "dwelling")):
            print(index + 1, repr(raw[:170]), flush=True)
