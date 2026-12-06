# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.2WK.xls")
sheet = book.sheet_by_index(0)
for index in range(100, sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label:
        print(index, label[:70], sheet.cell_value(index, 1))
