# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\gm_ihs2015_se.pdf")
page = reader.pages[54]
found = []

def visit(text, cm, tm, fontDict, fontSize):
    if text and text.strip():
        found.append(text)

page.extract_text(visitor_text=visit)
print("objects", len(found), flush=True)
print(" ".join(found)[:1500], flush=True)
