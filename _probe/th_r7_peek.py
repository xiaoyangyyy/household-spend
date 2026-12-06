# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.1WK.xls")
sheet = book.sheet_by_index(0)
print("ncols", sheet.ncols, "nrows", sheet.nrows)
for index in range(min(16, sheet.nrows)):
    cells = []
    for col in range(min(sheet.ncols, 14)):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:36]))
    if cells:
        print(index, cells)
print("--- year hunt")
for index in range(sheet.nrows):
    for col in range(min(sheet.ncols, 6)):
        value = str(sheet.cell_value(index, col))
        if "25" in value and any(ch.isdigit() for ch in value):
            if "ตาราง" not in value and len(value) < 80:
                print(index, col, value[:80])
