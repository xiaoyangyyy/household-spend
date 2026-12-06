# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T2 WK-45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(repr(str(sheet.cell_value(0, 0))[:180]))
for index in range(sheet.nrows):
    label = ""
    for col in range(2):
        value = str(sheet.cell_value(index, col)).replace("\n", " ")
        if value.strip():
            label = value
            break
    national = sheet.cell_value(index, 1)
    if label.strip():
        print(index, repr(label[:55]), national if isinstance(national, float) else "")
