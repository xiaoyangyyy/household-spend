# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rJ")
for name in ("ตาราง 6.xls", "ตาราง 7.xls"):
    path = next(item for item in root.rglob(name) if item.is_file() and item.name == name)
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("==", path.name, sheet.ncols, sheet.nrows)
    year = ""
    for index in range(sheet.nrows):
        for col in range(min(sheet.ncols, 3)):
            value = str(sheet.cell_value(index, col))
            if "พ.ศ" in value:
                year = " ".join(value.split())[:100]
    print("year", year)
    for index in range(12):
        cells = []
        for col in range(sheet.ncols):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value and not value[:1].isascii():
                cells.append((col, value[:28]))
        if cells:
            print(index, cells)
    print("--- data ---")
    for index in range(10, 24):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        total = sheet.cell_value(index, 1)
        if label or isinstance(total, float):
            print(index, label[:36], total if isinstance(total, float) else "")
