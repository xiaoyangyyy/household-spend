# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
sheet = xlrd.open_workbook(next(folder.rglob("T3.2WK.xls"))).sheet_by_index(0)
for index in range(105, sheet.nrows):
    cells = []
    for col in range(min(4, sheet.ncols)):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append(f"{col}:{value[:50]}")
    national = sheet.cell_value(index, 1)
    if cells or isinstance(national, float):
        print(index, " | ".join(cells), "" if not isinstance(national, float) else national)
