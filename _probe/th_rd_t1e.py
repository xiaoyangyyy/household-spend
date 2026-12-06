# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T1 WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(158, 162):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
for index in range(218, 222):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
for index in range(304, 308):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
for index in range(321, 325):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
for index in range(349, 357):
    print(index, repr(str(sheet.cell_value(index, 0))[:55]), sheet.cell_value(index, 1))
for index in range(425, 429):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
for index in range(511, 516):
    print(index, repr(str(sheet.cell_value(index, 0))[:50]), sheet.cell_value(index, 1))
print("--- headers ---")
for index in range(sheet.nrows):
    if str(sheet.cell_value(index, 0)).strip():
        continue
    for col in range(1, 3):
        value = str(sheet.cell_value(index, col)).strip()
        if value:
            print(index, col, value[:30])
