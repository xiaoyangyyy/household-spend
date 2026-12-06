# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\ug1").rglob("Table 7_WK58.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for col in range(sheet.ncols):
    parts = []
    for index in range(4, 12):
        value = str(sheet.cell_value(index, col)).strip()
        if value and not value[:1].isascii():
            parts.append(value)
    if parts:
        print(col, " / ".join(parts))
