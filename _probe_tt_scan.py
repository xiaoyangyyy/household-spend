# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("tt_exp.xls", "tt_5_1.xls", "tt_5_2.xls"):
    book = xlrd.open_workbook(ROOT / name)
    print("FILE", name, book.sheet_names(), flush=True)
    for sheet in book.sheets():
        print(" SHEET", sheet.name, sheet.nrows, sheet.ncols, flush=True)
        for r in range(min(sheet.nrows, 22)):
            vals = []
            for c in range(min(sheet.ncols, 10)):
                value = sheet.cell_value(r, c)
                if value != "":
                    vals.append(str(value)[:36])
            if vals:
                print(f"  {r}", " | ".join(vals), flush=True)
    print("---", flush=True)
