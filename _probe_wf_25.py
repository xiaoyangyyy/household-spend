# -*- coding: utf-8 -*-
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\wf_vol4_text.txt").read_text(encoding="utf-8")
start = 0
count = 0
while True:
    index = text.find("2_5", start)
    if index < 0:
        break
    count += 1
    line = text[text.rfind("\n", 0, index) + 1: text.find("\n", index)]
    print(count, repr(line[:140]))
    start = index + 3
print("--- body food quintile ---")
index = text.find("17 043 900")
print(repr(text[text.rfind("\n", 0, index) + 1: text.find("\n", index)][:160]))
print("--- before it ---")
prev = text.rfind("\n", 0, text.rfind("\n", 0, index))
print(repr(text[prev + 1: text.rfind("\n", 0, index)][:160]))
