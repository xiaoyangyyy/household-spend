# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\az")
for name in ("032en.xls", "033_34en.xls"):
    sheet = xlrd.open_workbook(root / name).sheet_by_index(0)
    print("==", name, sheet.nrows, sheet.ncols, flush=True)
    for index in range(min(16, sheet.nrows)):
        cells = []
        for col in range(sheet.ncols):
            value = sheet.cell_value(index, col)
            if value in ("", None):
                continue
            cells.append(f"{col}:{str(value).strip()[:32]}")
        if cells:
            print(index, " | ".join(cells)[:260], flush=True)
    print("last labels", flush=True)
    for index in range(max(0, sheet.nrows - 4), sheet.nrows):
        print(index, str(sheet.cell_value(index, 1) or sheet.cell_value(index, 0))[:80], flush=True)
