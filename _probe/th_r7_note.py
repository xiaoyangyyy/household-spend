# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.2WK.xls")
sheet = book.sheet_by_index(0)
print("merged", list(sheet.merged_cells)[:20])
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label.startswith("อาหารและเครื่องดื่ม") or "1/" in label or label.startswith("ที่มา") or label.startswith("หมายเหตุ"):
        print(index, label[:90], [sheet.cell_value(index, col) for col in (1, 2, 5)])
