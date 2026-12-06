# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\uf3")
for item in root.rglob("*.xls"):
    if "7" in item.stem and item.is_file():
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        for col in range(sheet.ncols):
            for index in range(4, 12):
                value = str(sheet.cell_value(index, col))
                if "เชิงเศรษฐกิจ" in value:
                    print(item.name, col)
