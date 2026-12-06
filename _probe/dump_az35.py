# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe\az")


def dump(name, sheet_index=0):
    sheet = xlrd.open_workbook(folder / name).sheet_by_index(sheet_index)
    print("====", name, sheet.name, sheet.nrows, sheet.ncols, flush=True)
    for row in range(sheet.nrows):
        cells = []
        for col in range(sheet.ncols):
            value = sheet.cell_value(row, col)
            if value != "":
                cells.append(f"{col}:{value!r}"[:90])
        if cells:
            print(row, " | ".join(cells))


dump("035_38en.xls", 0)
print()
dump("035_38en.xls", 1)
