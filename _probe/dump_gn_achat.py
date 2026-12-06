# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gn_ehcvm.pdf")
page = reader.pages[110]
found = []

def visit(text, cm, tm, fontDict, fontSize):
    if text and text.strip():
        found.append((round(tm[5], 1), round(tm[4], 1), text))

page.extract_text(visitor_text=visit)
found.sort(key=lambda item: (-item[0], item[1]))
for y, x, text in found:
    if 700 <= y <= 710:
        print(y, x, repr(text), flush=True)
