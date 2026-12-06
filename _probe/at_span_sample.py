# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\at_main.xml").read_text(encoding="utf-8")
index = text.find("<text:s")
print(text[index - 180:index + 120])
print("---19a span---")
text = Path(r"D:\555\household-spend\_probe\at_19a.xml").read_text(encoding="utf-8")
index = text.find("<text:span")
print(text[index - 80:index + 160])
# style of T5
style = text.find('style:name="T5"')
print("---T5---")
print(text[style:style + 400])
