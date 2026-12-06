# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\ug1")
path = next(item for item in root.rglob("Table 6_WK58.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("rest", [(col, sheet.cell_value(11, col)) for col in (18, 20)])
print("food", repr(str(sheet.cell_value(14, 1))[:46]), sheet.cell_value(14, 4))
for index in range(sheet.nrows):
    value = " ".join(str(sheet.cell_value(index, 1) or sheet.cell_value(index, 0)).split())
    if value.startswith("1/"):
        print("mark", value[:90])
path = next(item for item in root.rglob("Table 7_WK58.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for col in range(sheet.ncols):
    for index in range(4, 12):
        text = str(sheet.cell_value(index, col))
        if "เชิงเศรษฐกิจ" in text or "ประมง" in text:
            print("col", col, text.strip()[:24])
            break
for index in range(12, 22):
    label = str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).strip()
    if label.startswith("ค่าใช้จ่ายทั้งสิ้น") or label.startswith("อาหาร และ"):
        print(index, label[:24], [(col, sheet.cell_value(index, col)) for col in (4, 7, 15)])
