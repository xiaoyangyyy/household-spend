# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rJ").rglob("ตาราง 6.xls") if item.is_file() and item.name == "ตาราง 6.xls")
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(4, 22):
    cells = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(index, col)
        if isinstance(value, float):
            cells.append((col, value))
        elif isinstance(value, str) and value.strip():
            cells.append((col, value.replace("\n", " ").strip()[:18]))
    print(index, cells)
