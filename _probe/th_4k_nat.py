# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\k1")
sheet = xlrd.open_workbook(next(item for item in root.rglob("Table 6_WK.xls") if item.is_file())).sheet_by_index(0)
print("bkk", repr(str(sheet.cell_value(7, 7))[:20]))
print("food", repr(str(sheet.cell_value(14, 1))[:42]), sheet.cell_value(14, 4))
for index in range(sheet.nrows):
    value = " ".join(str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).split())
    if value.startswith("1/"):
        print("mark", value[:80])
sheet = xlrd.open_workbook(next(item for item in root.rglob("Table 7_WK.xls") if item.is_file())).sheet_by_index(0)
print("t7", sheet.ncols)
for col in (4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 26):
    parts = [str(sheet.cell_value(index, col)).strip() for index in range(4, 12)]
    text = " | ".join(part for part in parts if part and not part[:1].isascii())
    if text:
        print(col, text[:70])
for index in range(12, 22):
    label = str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).strip()
    if label.startswith("ค่าใช้จ่ายทั้งสิ้น") or label.startswith("อาหาร และ"):
        print(index, label[:22], [(col, sheet.cell_value(index, col)) for col in (4, 7, 15)])
