# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\Mp")
for name in ("ตาราง 7_GB.xls", "ตาราง 7_C.xls", "ตาราง 7_N.xls", "ตาราง 7_NE.xls", "ตาราง 7_S.xls"):
    sheet = xlrd.open_workbook(next(item for item in root.rglob(name) if item.is_file())).sheet_by_index(0)
    inactive = []
    for col in range(sheet.ncols):
        for index in range(4, 11):
            value = str(sheet.cell_value(index, col))
            if "เชิงเศรษฐกิจ" in value:
                inactive.append(col)
    for index in range(12, 20):
        label = str(sheet.cell_value(index, 0)).strip()
        if label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
            nums = {col: sheet.cell_value(index, col) for col in (4, 7, 15, 25, 26) if isinstance(sheet.cell_value(index, col), float)}
            print(name, "inactive", inactive, nums)
            break
