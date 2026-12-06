# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
for folder, name, cols in (
    ("t8c", "ตาราง 7_C.xls", (7, 15)),
    ("t8s", "ตาราง 7_S.xls", (7, 15)),
    ("t8gb", "ตาราง 7_GB.xls", (7, 13)),
):
    sheet = xlrd.open_workbook(next(item for item in (root / folder).rglob(name) if item.is_file())).sheet_by_index(0)
    for index in range(14, 22):
        label = str(sheet.cell_value(index, 1)).strip()
        if label.startswith("อาหาร และ"):
            print(folder, repr(label[:40]), [(col, sheet.cell_value(index, col)) for col in cols])
            break
