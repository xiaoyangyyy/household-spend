# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\to_hies2021.pdf")
chunks = []
for index in list(range(81, 90)) + list(range(102, 112)):
    text = reader.pages[index].extract_text() or ""
    chunks.append(f"\n===== {index} =====\n{text}")
path = r"D:\555\household-spend\_probe\to2021_body.txt"
open(path, "w", encoding="utf-8").write("".join(chunks))
print(len("".join(chunks)), flush=True)
