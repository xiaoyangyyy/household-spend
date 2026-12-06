# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.2WK.xls")
sheet = book.sheet_by_index(0)
print("ncols", sheet.ncols, "nrows", sheet.nrows)
for index in range(min(18, sheet.nrows)):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:42]))
    if cells:
        print(index, cells)
