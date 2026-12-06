# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rJ").rglob("ตาราง 6.xls") if item.is_file() and item.name == "ตาราง 6.xls")
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in (103, 104, 105, 106):
    print(index, "LABEL", repr(str(sheet.cell_value(index, 1))))
    nums = []
    for col in (4, 6, 7, 8, 9, 10, 12, 13):
        value = sheet.cell_value(index, col)
        if value != "":
            nums.append((col, value))
    print(" ", nums)
