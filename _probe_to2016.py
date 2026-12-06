# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:300], flush=True)
for index, page in enumerate(reader.pages[:12]):
    text = page.extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if low.startswith("table") and any(key in low for key in ("expend", "consum", "food", "income")):
            print(index + 1, line[:180], flush=True)
