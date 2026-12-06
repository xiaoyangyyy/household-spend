# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\at_19a.xml").read_text(encoding="utf-8")
index = text.find("Jahres")
print(text[index - 40:index + 180])
print("---")
index = text.find("Covid-Zeitraum", index + 10)
print(text[index - 80:index + 160])
