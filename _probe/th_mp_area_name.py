# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\Mp")
for name in ("ตาราง 6_GB.xls", "ตาราง 6_C.xls", "ตาราง 6_N.xls", "ตาราง 6_NE.xls", "ตาราง 6_S.xls", "ตาราง 7_GB.xls"):
    sheet = xlrd.open_workbook(next(item for item in root.rglob(name) if item.is_file())).sheet_by_index(0)
    title = " ".join(str(sheet.cell_value(0, 0)).split())
    print(name)
    print(title)
    for index in range(1, 5):
        for col in range(min(8, sheet.ncols)):
            value = " ".join(str(sheet.cell_value(index, col)).split())
            if value and ("ภาค" in value or "กรุง" in value or "Greater" in value or "Central" in value or "North" in value or "South" in value):
                print(" ", index, col, value[:80])
