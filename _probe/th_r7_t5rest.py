# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T5.2GB.xls", "T5.3.xls", "T5.4xls.xls"):
    book = xlrd.open_workbook(folder / name)
    sheet = book.sheet_by_index(0)
    print("====", name, sheet.ncols, sheet.nrows)
    print(repr(str(sheet.cell_value(1, 0))[:180]))
    for index in range(4, 16):
        cells = []
        for col in range(sheet.ncols):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                cells.append((col, value[:24]))
        if cells:
            print(index, cells)
