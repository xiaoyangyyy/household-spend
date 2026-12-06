# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T7WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(path.name, sheet.ncols, sheet.nrows)
for index in range(3):
    value = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if value:
        print("title", index, value[:140])
for index in range(3, 12):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value and not value[:1].isascii():
            cells.append((col, value[:24]))
    if cells:
        print(index, cells)
print("--- rows ---")
for index in range(10, 28):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    total = sheet.cell_value(index, 3)
    if label or isinstance(total, float):
        print(index, label[:28], total if isinstance(total, float) else "")
