# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\rj").rglob("T3.1WK-45*.xls"))
sheet = xlrd.open_workbook(folder).sheet_by_index(0)
print(folder.name, sheet.ncols, sheet.nrows)
print(repr(str(sheet.cell_value(0, 0) or sheet.cell_value(1, 0))[:180]))
for index in range(0, 22):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:26]))
    if cells:
        print(index, cells)
