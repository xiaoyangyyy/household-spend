# -*- coding: utf-8 -*-
import xlrd
from openpyxl import load_workbook
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
for name in (
    "bdf2019-depenses-monetaires.xls",
    "bdf2019-depenses-monetaires-agregrees.xls",
    "bdf2019-depenses-monetaires-detaillees.xls",
    "bdf2019-autoconsommation.xls",
):
    book = xlrd.open_workbook(str(root / name))
    print(f"\n==== {name} sheets {book.nsheets} ====", flush=True)
    for sheet in book.sheets()[:2]:
        print("SHEET", sheet.name, sheet.nrows, sheet.ncols)
        for row in range(min(8, sheet.nrows)):
            vals = [sheet.cell_value(row, col) for col in range(min(6, sheet.ncols))]
            print(vals)
