# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\at_04.xml").read_text(encoding="utf-8")
for needle in ("Allgemein-", "Fachhoch", "einkommen<text:span", "Äquivalenzeinkommen"):
    index = text.find(needle)
    print("----", needle, index)
    if index != -1:
        print(text[index:index + 220].replace("><", ">\n<"))
