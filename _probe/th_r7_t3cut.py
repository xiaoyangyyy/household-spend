# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T3.3GB.xls", "T3.4WK.xls", "T3.5WK.xls"):
    sheet = xlrd.open_workbook(next(folder.rglob(name))).sheet_by_index(0)
    for index in range(90, sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith(("ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ซื้อ", "ที่มา", "1/")):
            print(name, index, label[:40])
