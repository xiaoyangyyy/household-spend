# -*- coding: utf-8 -*-
from pathlib import Path

xml = Path(r"D:\555\household-spend\_probe\at_edu.xml").read_text(encoding="utf-8")
start = 0
seen = 0
while seen < 4:
    pos = xml.find("BMS", start)
    if pos < 0:
        break
    print(xml[pos - 80:pos + 120].replace("\n", " "))
    print("---")
    start = pos + 3
    seen += 1
