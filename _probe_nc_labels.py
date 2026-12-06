# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")


def labels(path, sheet_name, col=0, start=7):
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_name(sheet_name)
    print("====", path.name, "|", sheet_name, sheet.nrows, sheet.ncols, flush=True)
    for row in range(sheet.nrows):
        bits = []
        for c in range(sheet.ncols):
            value = sheet.cell_value(row, c)
            if value != "":
                bits.append(f"{c}:{value}")
        if row < 9 or row > sheet.nrows - 4:
            print(row, " || ".join(str(b)[:70] for b in bits), flush=True)
    print("-- labels --", flush=True)
    for row in range(start, sheet.nrows):
        value = sheet.cell_value(row, col)
        if value != "":
            print(" ", row, str(value)[:90], flush=True)


book = xlrd.open_workbook(folder / "bdf2019-depenses-monetaires.xls")
for name in book.sheet_names():
    sheet = book.sheet_by_name(name)
    print("SHEET", name, sheet.nrows, sheet.ncols, flush=True)

labels(folder / "bdf2019-depenses-monetaires-agregrees.xls", "Age personne de référence")
print("==== AUTO ====", flush=True)
auto = xlrd.open_workbook(folder / "bdf2019-autoconsommation.xls")
for sheet in auto.sheets():
    print("SHEET", sheet.name, sheet.nrows, sheet.ncols, flush=True)
    for row in range(min(10, sheet.nrows)):
        bits = [f"{c}:{sheet.cell_value(row, c)}" for c in range(min(sheet.ncols, 8)) if sheet.cell_value(row, c) != ""]
        if bits:
            print(row, " || ".join(str(b)[:70] for b in bits), flush=True)
    for row in range(max(0, sheet.nrows - 3), sheet.nrows):
        bits = [f"{c}:{sheet.cell_value(row, c)}" for c in range(min(sheet.ncols, 6)) if sheet.cell_value(row, c) != ""]
        if bits:
            print(row, " || ".join(str(b)[:70] for b in bits), flush=True)
