# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2016.pdf")
want = ("Table 10:", "Table 11:", "Table 22:", "Table 32:", "Table 88:")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if any(key in text for key in want) and "List of tables" not in text:
        print(f"\n===== PDF {index + 1} {len(text)} =====")
        print(text[:1800])
