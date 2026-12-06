# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rj")
for name in ("T1 Wk- 45*.xls", "T2 WK-45*.xls"):
    path = next(item for item in root.rglob(name) if item.is_file())
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("====", path.name, sheet.ncols, sheet.nrows)
    for index in range(min(16, sheet.nrows)):
        cells = []
        for col in range(sheet.ncols):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                cells.append((col, value[:28]))
        if cells:
            print(index, cells)
    print("--- labels ---")
    for index in range(sheet.nrows):
        label = ""
        for col in range(3):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                label = f"{col}:{value[:40]}"
                break
        if label:
            print(index, label)
