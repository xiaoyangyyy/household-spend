# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T7WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    total = sheet.cell_value(index, 1)
    food = sheet.cell_value(index, 2)
    if label:
        print(index, label[:50], total if isinstance(total, float) else "", food if isinstance(food, float) else "")
