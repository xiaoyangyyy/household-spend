# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\t8wk")
path = next(item for item in root.rglob("ตาราง 6_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("bkk", repr(sheet.cell_value(7, 7)))
print("food", repr(str(sheet.cell_value(14, 1))[:55]))
for index in range(sheet.nrows):
    for col in range(3):
        value = " ".join(str(sheet.cell_value(index, col)).split())
        if value.startswith("1/") or "พ.ศ" in value:
            print("mark", index, value[:110])
path = next(item for item in root.rglob("ตาราง 7_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(14, 22):
    label = ""
    for col in range(3):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip():
            label = value.strip()[:30]
            break
    if label.startswith("อาหาร และ"):
        print("job food", label, sheet.cell_value(index, 7), sheet.cell_value(index, 15))
