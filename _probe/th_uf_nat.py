# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\uf1")
path = next(item for item in root.rglob("Table 6.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("row11")
for col in range(sheet.ncols):
    value = sheet.cell_value(11, col)
    if isinstance(value, float):
        print(col, value)
print("food", repr(str(sheet.cell_value(14, 1))[:50]), sheet.cell_value(14, 4))
for index in range(sheet.nrows):
    for col in range(2):
        value = " ".join(str(sheet.cell_value(index, col)).split())
        if value.startswith("1/") or "พ.ศ" in value:
            print("mark", value[:100])
path = next(item for item in root.rglob("Table 7.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("t7", sheet.ncols)
for index in range(12, 20):
    label = ""
    for col in range(2):
        value = str(sheet.cell_value(index, col)).strip()
        if value:
            label = value[:28]
            break
    if label.startswith("ค่าใช้จ่ายทั้งสิ้น") or label.startswith("อาหาร และ"):
        nums = [(col, sheet.cell_value(index, col)) for col in (4, 7, 15) if isinstance(sheet.cell_value(index, col), float)]
        print(index, label, nums)
for col in (11, 26):
    parts = []
    for index in range(4, 11):
        value = str(sheet.cell_value(index, col)).strip()
        if value and not value[:1].isascii():
            parts.append(value)
    print("col", col, " / ".join(parts)[:60])
