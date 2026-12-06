# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rj")
for name in ("T3.1WK-45*.xls", "T3.2WK-45*.xls", "T5.1WK-45*.xls", "T5.2WK-45*.xls"):
    path = next(item for item in root.rglob(name) if item.is_file())
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("====", path.name)
    started = False
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            started = True
        if not started or not label:
            continue
        national = sheet.cell_value(index, 1)
        print(index, label[:34], national if isinstance(national, float) else "")
        if label.startswith(("ที่มา", "1/")):
            break
