# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe\az")
for name in (
    "035_38en.xls",
    "039_40en.xls",
    "041_42en.xls",
    "043_44en.xls",
    "045_46en.xls",
    "047_50en.xls",
    "051_52en.xls",
    "053_54en.xls",
):
    book = xlrd.open_workbook(folder / name)
    print("====", name, book.sheet_names(), flush=True)
    for sheet in book.sheets():
        print("--", sheet.name, sheet.nrows, sheet.ncols)
        for row in range(min(6, sheet.nrows)):
            cells = []
            for col in range(sheet.ncols):
                value = sheet.cell_value(row, col)
                if value != "":
                    cells.append(f"{col}:{value}")
            print(row, " | ".join(str(c)[:80] for c in cells)[:300])
