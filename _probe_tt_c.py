# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe").glob("tt_5_18*.xls"))
sheet = xlrd.open_workbook(path).sheet_by_index(0)
print("rows", sheet.nrows, "cols", sheet.ncols, flush=True)
print("title", repr(sheet.cell_value(1, 0))[:160], flush=True)
for r in (3, 4, 6, 7, 8):
    print("ROW", r, flush=True)
    for c in range(min(sheet.ncols, 12)):
        value = sheet.cell_value(r, c)
        if value != "":
            print(" ", c, repr(value)[:90], flush=True)
