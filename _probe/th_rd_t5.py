# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T5WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(path.name, sheet.ncols, sheet.nrows)
for index in range(4):
    for col in range(3):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            print("title", index, col, value[:140])
for index in range(3, 18):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:16]))
    if cells:
        print(index, cells)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
        print("cut", index)
        break
