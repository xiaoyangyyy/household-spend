# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\az")
for name in ("e003en.xls", "030en.xls"):
    sheet = xlrd.open_workbook(root / name).sheet_by_index(0)
    print("==", name, sheet.nrows, sheet.ncols, flush=True)
    for index in range(sheet.nrows):
        cells = []
        for col in range(sheet.ncols):
            cell = sheet.cell(index, col)
            if cell.value in ("", None):
                continue
            cells.append(f"{col}:{cell.value!r}"[:40])
        if cells:
            print(index, " ".join(cells)[:240], flush=True)
    print("formats row5", [sheet.cell(5, col).xf_index for col in range(min(6, sheet.ncols))], flush=True)
