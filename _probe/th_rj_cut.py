# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(p for p in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T3.1WK-45*.xls") if p.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label.startswith(("ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ที่มา", "1/")):
        print(index, label[:50])
