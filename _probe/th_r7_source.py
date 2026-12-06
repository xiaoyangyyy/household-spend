# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T3.3GB.xls", "T3.4WK.xls", "T3.5WK.xls"):
    sheet = xlrd.open_workbook(next(folder.rglob(name))).sheet_by_index(0)
    print("====", name)
    started = False
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            started = True
        if not started or not label:
            continue
        national = sheet.cell_value(index, 1)
        shown = national if isinstance(national, float) else ""
        print(index, label[:42], shown)
        if label.startswith("ที่มา"):
            break
