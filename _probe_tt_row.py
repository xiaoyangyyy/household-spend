# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

book = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\tt_exp.xls"))
sheet = book.sheet_by_name("T6.1")
for r in (6, 10):
    for c in range(sheet.ncols):
        value = sheet.cell_value(r, c)
        if value != "":
            print(r, c, repr(value)[:120], flush=True)
print("T6.2 title", flush=True)
sheet = book.sheet_by_name("T6.2")
for r in range(5):
    for c in range(sheet.ncols):
        value = sheet.cell_value(r, c)
        if value != "":
            print(r, c, repr(value)[:140], flush=True)
sheet = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\tt_5_1.xls")).sheet_by_index(0)
print("CATS", flush=True)
for r in range(6, sheet.nrows):
    print(repr(sheet.cell_value(r, 0)), flush=True)
