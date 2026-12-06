# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")


def dump(path, sheet_name, max_rows=None):
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_name(sheet_name)
    print("====", path.name, sheet_name, sheet.nrows, sheet.ncols, flush=True)
    limit = sheet.nrows if max_rows is None else min(max_rows, sheet.nrows)
    for row in range(limit):
        cells = []
        for col in range(sheet.ncols):
            value = sheet.cell_value(row, col)
            if value == "":
                continue
            cells.append(f"{col}:{value}")
        if cells:
            print(row, " || ".join(str(c)[:80] for c in cells), flush=True)


dump(folder / "bdf2019-depenses-monetaires.xls", "Dépenses")
print("---TAIL alimentaire---", flush=True)
book = xlrd.open_workbook(folder / "bdf2019-depenses-monetaires.xls")
sheet = book.sheet_by_name("alimentaire")
for row in range(sheet.nrows - 8, sheet.nrows):
    cells = [f"{col}:{sheet.cell_value(row, col)}" for col in range(sheet.ncols) if sheet.cell_value(row, col) != ""]
    if cells:
        print(row, " || ".join(str(c)[:90] for c in cells), flush=True)
print("---TAIL lieux---", flush=True)
sheet = book.sheet_by_name("lieux d'achat")
for row in range(sheet.nrows - 6, sheet.nrows):
    cells = [f"{col}:{sheet.cell_value(row, col)}" for col in range(sheet.ncols) if sheet.cell_value(row, col) != ""]
    if cells:
        print(row, " || ".join(str(c)[:90] for c in cells), flush=True)
