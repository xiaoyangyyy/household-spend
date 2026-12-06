# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe").glob("tt_5_15*.xls"))
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("rows", sheet.nrows, "cols", sheet.ncols, flush=True)
for r in (6, 8, 9, 10):
    print("ROW", r, flush=True)
    for c in range(sheet.ncols):
        value = sheet.cell_value(r, c)
        if value != "":
            print(" ", c, repr(value)[:100], flush=True)
