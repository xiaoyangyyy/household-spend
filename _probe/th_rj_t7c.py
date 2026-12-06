# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rj").rglob("T7WK-45*.xls") if item.is_file())
book = xlrd.open_workbook(path, formatting_info=True)
sheet = book.sheet_by_index(0)
print("merged", sheet.merged_cells)
for index in range(11, 20):
    cells = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(index, col)
        if value != "":
            cells.append((col, str(value).replace("\n", " ")[:30]))
    print(index, cells)
