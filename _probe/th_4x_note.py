# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

sheet = xlrd.open_workbook(next(item for item in Path(r"D:\555\household-spend\_probe\th\x1").rglob("Table 6_WK62.xls") if item.is_file())).sheet_by_index(0)
for index in range(sheet.nrows):
    value = " ".join(str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).split())
    if value.startswith("1/"):
        print(value[:90])
