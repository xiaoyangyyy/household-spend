# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T5.2WK-45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(3):
    for col in range(4):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            print(index, col, value[:120])
