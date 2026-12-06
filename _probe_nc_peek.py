# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")
for path in sorted(folder.glob("bdf2019*.xls")):
    print("FILE", path.name, path.stat().st_size, flush=True)
    book = xlrd.open_workbook(path)
    for sheet in book.sheets():
        print(" SHEET", sheet.name, sheet.nrows, sheet.ncols, flush=True)
        for row in range(min(12, sheet.nrows)):
            cells = []
            for col in range(min(8, sheet.ncols)):
                value = sheet.cell_value(row, col)
                if value != "":
                    cells.append(str(value)[:40])
            if cells:
                print("  ", row, " | ".join(cells), flush=True)
