# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
sheet = xlrd.open_workbook(next(item for item in (root / "i7").rglob("Table 6_WK_64.xls") if item.is_file())).sheet_by_index(0)
print("bkk", repr(str(sheet.cell_value(7, 7))[:18]))
for index in range(sheet.nrows):
    label = ""
    for col in range(3):
        value = str(sheet.cell_value(index, col)).strip()
        if value:
            label = value
            break
    if label.startswith("อาหาร และ"):
        print("food", repr(label[:42]), sheet.cell_value(index, 4))
        break
    if label.startswith("1/"):
        print("mark", label[:80])
sheet = xlrd.open_workbook(next(item for item in (root / "i7").rglob("Table 7_WK_64.xls") if item.is_file())).sheet_by_index(0)
for col in (7, 15, 26):
    parts = [str(sheet.cell_value(index, col)).strip() for index in range(4, 12)]
    print(col, " | ".join(part for part in parts if part and not part[:1].isascii())[:55])
for index in range(12, 24):
    label = str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).strip()
    if label.startswith("ค่าใช้จ่ายทั้งสิ้น") or label.startswith("อาหาร และ"):
        print(label[:18], [(col, sheet.cell_value(index, col)) for col in (4, 7, 15)])
sheet = xlrd.open_workbook(next(item for item in (root / "i2").rglob("Table 6_NE_64.xls") if item.is_file())).sheet_by_index(0)
print("NE headers")
for index in range(4, 10):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).strip()
        if value and not value[:1].isascii():
            cells.append((col, value[:16]))
    if cells:
        print(index, cells)
