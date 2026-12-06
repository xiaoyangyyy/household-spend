# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\Mp").rglob("ตาราง 6_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("size", sheet.ncols, sheet.nrows)
for index in range(sheet.nrows):
    for col in range(3):
        value = " ".join(str(sheet.cell_value(index, col)).split())
        if "พ.ศ" in value or value.startswith("1/"):
            print("mark", index, col, value[:120])
for index in range(3, 16):
    cells = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(index, col)
        if isinstance(value, float):
            cells.append((col, value))
        elif isinstance(value, str) and value.strip():
            cells.append((col, value.replace("\n", " ").strip()[:16]))
    print(index, cells)
