# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\Mp")
path = next(item for item in root.rglob("ตาราง 6_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("food", repr(str(sheet.cell_value(14, 1))[:50]))
path = next(item for item in root.rglob("ตาราง 7_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("t7", sheet.ncols, sheet.nrows)
for col in range(sheet.ncols):
    parts = []
    for index in range(4, 12):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
            parts.append(value.strip())
    if parts:
        print(col, " / ".join(parts))
print("--- totals ---")
for index in range(12, 20):
    label = ""
    for col in range(3):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip():
            label = value.strip()[:24]
            break
    nums = [(col, sheet.cell_value(index, col)) for col in range(sheet.ncols) if isinstance(sheet.cell_value(index, col), float)]
    if nums:
        print(index, label, nums[:6])
