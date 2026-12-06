# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("lb_avg.xls", "lb_indiv.xls", "lb_size.xls", "lb_region.xls", "lb_hhcat.xls", "lb_inc.xls"):
    book = xlrd.open_workbook(ROOT / name)
    print("FILE", name, book.sheet_names(), flush=True)
    for sheet in book.sheets():
        print(" SHEET", sheet.name, sheet.nrows, sheet.ncols, flush=True)
        for r in range(min(sheet.nrows, 18)):
            vals = []
            for c in range(min(sheet.ncols, 8)):
                value = sheet.cell_value(r, c)
                if value != "":
                    vals.append(str(value)[:40])
            if vals:
                print(f"  {r}", " | ".join(vals), flush=True)
    print("---", flush=True)
