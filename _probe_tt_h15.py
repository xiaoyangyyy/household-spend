# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe").glob("tt_5_15*.xls"))
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for r in (3, 4):
    print("ROW", r, flush=True)
    for c in range(sheet.ncols):
        value = sheet.cell_value(r, c)
        if value != "":
            print(" ", c, repr(value)[:80], flush=True)
