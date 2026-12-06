# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T7WK-45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(10, sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    total = sheet.cell_value(index, 3)
    if label or isinstance(total, float):
        print(index, label[:40], total if isinstance(total, float) else "")
print("--- notes ---")
for index in range(145, sheet.nrows):
    for col in range(3):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            print(index, col, value)
