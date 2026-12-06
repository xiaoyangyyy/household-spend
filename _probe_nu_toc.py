# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\nu_hies2016.pdf")
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:400], flush=True)
for index, page in enumerate(reader.pages[:18]):
    for line in (page.extract_text() or "").splitlines():
        low = line.lower()
        if "table" in low and any(key in low for key in ("expend", "consum", "food", "coicop")):
            print(index + 1, " ".join(line.split())[:180], flush=True)
