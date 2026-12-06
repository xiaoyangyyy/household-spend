# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\Mm").rglob("ตาราง 6_50.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print(repr(sheet.cell_value(7, 6)))
print(repr(str(sheet.cell_value(14, 1))[:40]))
print(repr(str(sheet.cell_value(109, 0) or sheet.cell_value(109, 1))[:80]))
