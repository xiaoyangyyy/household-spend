# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

sheet = xlrd.open_workbook(next(item for item in Path(r"D:\555\household-spend\_probe\th\i7").rglob("Table 6_WK_64.xls") if item.is_file())).sheet_by_index(0)
for index in range(max(0, sheet.nrows - 8), sheet.nrows):
    for col in range(min(4, sheet.ncols)):
        value = " ".join(str(sheet.cell_value(index, col)).split())
        if value:
            print(index, col, value[:100])
