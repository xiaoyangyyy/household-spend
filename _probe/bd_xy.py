# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
want = {"129", "130", "131", "191", "192", "193", "iled", "Parbo"}
for index in range(111, 115):
    tokens = []

    def visitor(text, cm, tm, font_dict, font_size):
        piece = text.strip()
        if piece:
            tokens.append((tm[5], tm[4], piece))

    reader.pages[index].extract_text(visitor_text=visitor)
    for y, x, text in tokens:
        if text in want or "Non-Parbo" in text or text.startswith("130") or text.startswith("192"):
            print(index + 1, f"{y:7.1f} {x:7.1f} {text}", flush=True)
