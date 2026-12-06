# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T3.2WK-45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(path.name, sheet.ncols, sheet.nrows)
print(repr(str(sheet.cell_value(0, 0))[:160]))
for index in range(3, 20):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:24]))
    if cells:
        print(index, cells)
