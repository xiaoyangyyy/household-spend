# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.1WK.xls")
sheet = book.sheet_by_index(0)
for index in range(12, 40):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if not label:
        continue
    print(index, label[:55], sheet.cell_value(index, 1), sheet.cell_value(index, 2), sheet.cell_value(index, 4))
