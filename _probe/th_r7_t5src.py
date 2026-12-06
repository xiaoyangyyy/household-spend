# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T5.1WK.xls", "T5.2GB.xls", "T5.3.xls", "T5.4xls.xls"):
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
        low = sheet.cell_value(index, 2)
        high = sheet.cell_value(index, 11)
        print(index, label[:36], national if isinstance(national, float) else "", low if isinstance(low, float) else "", high if isinstance(high, float) else "")
        if label.startswith("ที่มา"):
            break
