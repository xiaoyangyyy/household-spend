# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
page = reader.pages[113]
tokens = []

def visitor(text, cm, tm, font_dict, font_size):
    piece = text.strip()
    if piece:
        tokens.append((round(tm[5], 1), round(tm[4], 1), piece))

page.extract_text(visitor_text=visitor)
for y, x, text in sorted(tokens, key=lambda item: (-item[0], item[1])):
    if "Restaurant" in text or "Garlic" in text or "011742" in text or "members" in text or text in {"159"}:
        print(f"{y:7.1f} {x:7.1f} {text}")
        # nearby
print("--- nearby restaurant/garlic ---")
ys = {y for y, x, text in tokens if "Restaurant" in text or text == "Garlic" or "members" in text}
for y, x, text in sorted(tokens, key=lambda item: (-item[0], item[1])):
    if any(abs(y - anchor) < 14 for anchor in ys):
        print(f"{y:7.1f} {x:7.1f} {text}")
