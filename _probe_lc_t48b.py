# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\lc_slc2016.pdf")
for index in (68, 85):
    text = reader.pages[index].extract_text() or ""
    open(rf"D:\555\household-spend\_probe\lc_p{index}.txt", "w", encoding="utf-8").write(text)
    print(index, len(text), flush=True)
# find the real table title
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "Table 4.8:" in text or "Gini Coefficient" in text and "Median" in text:
        print("HIT", index, flush=True)
