# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
sheet = xlrd.open_workbook(next(folder.rglob("T1WK.xls"))).sheet_by_index(0)
print("ncols", sheet.ncols, "nrows", sheet.nrows)
print(repr(str(sheet.cell_value(0, 1))[:240]))
print("--- headers ---")
for col in range(sheet.ncols):
    parts = []
    for index in range(3, 9):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value and value not in parts:
            parts.append(value)
    if parts:
        print(col, " | ".join(parts)[:100])
print("--- rows ---")
for index in range(9, sheet.nrows):
    label = ""
    for col in range(0, 5):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            label = f"{col}:{value[:40]}"
            break
    nums = []
    for col in range(5, sheet.ncols):
        raw = sheet.cell_value(index, col)
        if isinstance(raw, float):
            nums.append(f"{col}:{raw}")
    if label or nums:
        print(index, label, " ".join(nums))
