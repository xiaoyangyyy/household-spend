# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
bands = [(112, 100, 150), (113, 240, 290)]
for index, low, high in bands:
    tokens = []

    def visitor(text, cm, tm, font_dict, font_size):
        piece = text.strip()
        if piece:
            tokens.append((round(tm[5], 1), round(tm[4], 1), piece))

    reader.pages[index].extract_text(visitor_text=visitor)
    print("====", index + 1, flush=True)
    for y, x, text in sorted(tokens, key=lambda item: (-item[0], item[1])):
        if low <= y <= high and x >= 430:
            print(f"{y:7.1f} {x:7.1f} {text}")
