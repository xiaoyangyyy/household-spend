# -*- coding: utf-8 -*-
import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires-detaillees.xls")
print("sheets", [sheet.name for sheet in book.sheets()], flush=True)
sheet = book.sheet_by_index(1)
for row in range(8, 25):
    vals = [sheet.cell_value(row, col) for col in range(sheet.ncols)]
    print(row, vals)
