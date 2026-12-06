# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T3.2WK-45*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label.startswith(("ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ที่มา", "1/")):
        print(index, label[:40])
