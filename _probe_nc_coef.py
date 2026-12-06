# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

sheet = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires-agregrees.xls")).sheet_by_name("Taille du ménage")
for row in range(sheet.nrows):
    for col in range(10, sheet.ncols):
        value = sheet.cell_value(row, col)
        text = str(value).lower()
        if value != "" and ("unit" in text or text.startswith("%") or "coeff" in text):
            print(row, col, value, flush=True)
print("--- left units ---", flush=True)
for row in range(sheet.nrows):
    value = sheet.cell_value(row, 0)
    if value != "" and "unit" in str(value).lower():
        print(row, value, flush=True)
print("substring", "coefficient" in "coeffcients budgétaires")
