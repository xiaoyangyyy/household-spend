# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T3.3GB.xls", "T3.4WK.xls", "T3.5WK.xls", "T1WK.xls", "T2WK.xls"):
    path = next(folder.rglob(name), None)
    print("====", name, "FOUND" if path else "MISSING")
    if path is None:
        continue
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("ncols", sheet.ncols, "nrows", sheet.nrows)
    print(repr(str(sheet.cell_value(0, 0))[:160]))
    for index in range(min(8, sheet.nrows)):
        cells = []
        for col in range(min(sheet.ncols, 14)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                cells.append((col, value[:28]))
        if cells:
            print(index, cells)
