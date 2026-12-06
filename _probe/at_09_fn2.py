# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\at_09.xml").read_text(encoding="utf-8")
index = text.find("einkommen")
print("count", text.count("einkommen"))
while index != -1 and index < len(text):
    snippet = text[index:index + 220]
    if "1" in snippet[:80]:
        print(snippet.replace("><", ">\n<")[:400])
        print("---")
        break
    index = text.find("einkommen", index + 9)
