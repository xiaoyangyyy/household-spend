# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ly_hies2022.pdf")
NUM = re.compile(r"\d[\d\.,]{2,}")
best = []
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    count = len(NUM.findall(text))
    best.append((count, index + 1))
best.sort(reverse=True)
print("top", best[:8], flush=True)
for count, number in best[:3]:
    text = reader.pages[number - 1].extract_text() or ""
    print("PAGE", number, count, flush=True)
    print(text[:1200], flush=True)
    print("====", flush=True)
