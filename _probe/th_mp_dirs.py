# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe\th\Mp")
for item in sorted({path.parent for path in root.rglob("ตาราง 6_*.xls")}):
    print(item.name)
    for child in sorted(item.glob("ตาราง 6_*.xls")):
        print(" ", child.name)
