# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")
for name in ("lb_region.xls", "lb_size.xls", "lb_hhcat.xls"):
    book = xlrd.open_workbook(ROOT / name)
    sheet = book.sheet_by_name("table 1")
    print("FILE", name, "rows", sheet.nrows, "cols", sheet.ncols, flush=True)
    for r in (0, 3, 4, 5, sheet.nrows - 1):
        for c in range(sheet.ncols):
            cell = sheet.cell(r, c)
            if cell.value != "":
                print(f"  {r},{c}", cell.ctype, repr(cell.value)[:90], flush=True)
    print("---", flush=True)
