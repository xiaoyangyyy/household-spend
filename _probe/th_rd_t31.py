# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T3.1WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("nrows", sheet.nrows, "ncols", sheet.ncols)
for index in range(sheet.nrows - 8, sheet.nrows):
    for col in range(min(3, sheet.ncols)):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            print(index, col, value[:100])
print("--- head ---")
for index in range(0, 18):
    cells = []
    for col in range(min(sheet.ncols, 12)):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:22]))
    if cells:
        print(index, cells)
