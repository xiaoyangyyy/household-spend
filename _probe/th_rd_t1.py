# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T1 WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(path.name, sheet.ncols, sheet.nrows)
for index in range(4):
    for col in range(min(sheet.ncols, 4)):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value.startswith(("ตาราง", "TABLE")):
            print("title", index, col, value[:150])
print("--- head ---")
for index in range(4, 16):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:20]))
    if cells:
        print(index, cells)
