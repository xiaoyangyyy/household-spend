# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\vu_hies2010.pdf")
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:320], flush=True)
for index, page in enumerate(reader.pages[:14]):
    text = page.extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if "table" in low and any(key in low for key in ("expend", "consum", "food")):
            print(index + 1, line[:180], flush=True)
