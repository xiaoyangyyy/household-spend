# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\Mm")
path = next(item for item in root.rglob("ตาราง 6_50.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("== t6", sheet.ncols, sheet.nrows)
for index in range(sheet.nrows):
    for col in range(min(3, sheet.ncols)):
        value = " ".join(str(sheet.cell_value(index, col)).split())
        if "พ.ศ" in value or value.startswith("1/"):
            print("mark", index, value[:110])
for index in range(4, 16):
    cells = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(index, col)
        if isinstance(value, float):
            cells.append((col, value))
        elif isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
            cells.append((col, value.strip()[:22]))
    if cells:
        print(index, cells)
path = next(item for item in root.rglob("ตาราง 7_50.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("== t7")
for col in (4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16):
    parts = []
    for index in range(4, 12):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
            parts.append(value.strip())
    print(col, " / ".join(parts))
for index in range(14, 20):
    label = ""
    for col in range(3):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip():
            label = value.strip()[:28]
            break
    nums = [(col, sheet.cell_value(index, col)) for col in (4, 6, 10) if isinstance(sheet.cell_value(index, col), float)]
    if label or nums:
        print(index, label, nums)
