# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rJ").rglob("ตาราง 6.xls") if item.is_file() and item.name == "ตาราง 6.xls")
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in (29, 32, 35, 89):
    cells = [(col, repr(sheet.cell_value(index, col))) for col in (4, 6, 12)]
    print(index, cells)
