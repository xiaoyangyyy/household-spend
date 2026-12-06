# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\tl_hies2011.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for line in text.splitlines():
        if "Table" in line and "contents" not in line.lower():
            print(f"{index}: {line.strip()[:160]}", flush=True)
