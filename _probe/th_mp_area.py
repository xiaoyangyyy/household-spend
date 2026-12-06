# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\Mp")
for name in ("ตาราง 6_GB.xls", "ตาราง 6_C.xls", "ตาราง 6_N.xls", "ตาราง 6_NE.xls", "ตาราง 6_S.xls"):
    sheet = xlrd.open_workbook(next(item for item in root.rglob(name) if item.is_file())).sheet_by_index(0)
    print("==", name)
    for index in range(4, 13):
        cells = []
        for col in range(sheet.ncols):
            value = sheet.cell_value(index, col)
            if isinstance(value, float):
                cells.append((col, value))
            elif isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
                cells.append((col, value.strip()[:20]))
        if cells:
            print(index, cells)
path = next(item for item in root.rglob("ตาราง 7_GB.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("== t7 gb cols")
for col in range(sheet.ncols):
    parts = []
    for index in range(4, 11):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
            parts.append(value.strip())
    if parts:
        print(col, " / ".join(parts)[:80])
