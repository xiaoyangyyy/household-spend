# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T5.1WK.xls")
sheet = book.sheet_by_index(0)
print(repr(str(sheet.cell_value(1, 0))[:240]))
for index in range(90, sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label:
        print(index, label[:60])
