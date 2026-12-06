# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rJ").rglob("ตาราง 7.xls") if item.is_file() and item.name == "ตาราง 7.xls")
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for col in (4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16):
    parts = []
    for index in range(4, 12):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
            parts.append(value.strip())
    print(col, " | ".join(parts))
print("nrows", sheet.nrows)
