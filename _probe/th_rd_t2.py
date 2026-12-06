# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T2 WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(path.name, sheet.ncols, sheet.nrows)
for index in range(4):
    value = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if value:
        print("title", index, value[:160])
for index in range(4, 18):
    cells = []
    for col in range(min(sheet.ncols, 8)):
        value = sheet.cell_value(index, col)
        text = str(value).replace("\n", " ").strip()
        if text:
            cells.append((col, text[:22]))
    if cells:
        print(index, cells)
print("--- tail ---")
for index in range(max(0, sheet.nrows - 6), sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    print(index, label[:40], sheet.cell_value(index, 1) if sheet.ncols > 1 else "")
