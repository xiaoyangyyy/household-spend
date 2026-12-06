# -*- coding: utf-8 -*-
import re
text = open(r"D:\555\household-spend\_probe\at_main.xml", encoding="utf-8").read()
for token in ("4170", "(2,5)", "11,62", "0,07"):
    index = text.find(token)
    print("\n==", token, index)
    print(text[max(0, index - 180):index + 80].replace("><", ">\n<")[:500])
