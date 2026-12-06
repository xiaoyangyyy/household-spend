# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rj")
for name in ("T5.1WK-45*.xls", "T5.2WK-45*.xls", "T5.3WK-45*.xls", "T5.4WK-45*.xls"):
    path = next(item for item in root.rglob(name) if item.is_file())
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("====", path.name, sheet.ncols, sheet.nrows)
    print(repr(str(sheet.cell_value(0, 0))[:150]))
    for index in range(3, 18):
        cells = []
        for col in range(sheet.ncols):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                cells.append((col, value[:18]))
        if cells:
            print(index, cells)
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            print("cut", index)
            break
