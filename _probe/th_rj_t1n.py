# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T1 Wk- 45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in (14, 15, 16, 17):
    print(index, str(sheet.cell_value(index, 0))[:40], sheet.cell_value(index, 1), sheet.cell_value(index, 2))
