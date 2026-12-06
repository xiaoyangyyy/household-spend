# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sn_ehcvm.pdf")
page = reader.pages[8]
items = []

def visitor(text, cm, tm, font_dict, font_size):
    if text and text.strip():
        items.append((round(tm[4], 1), round(tm[5], 1), text))

page.extract_text(visitor_text=visitor)
items.sort(key=lambda item: (-item[1], item[0]))
for x, y, text in items:
    if y > 620:
        print(f"{y:7.1f} {x:7.1f} {text}")
