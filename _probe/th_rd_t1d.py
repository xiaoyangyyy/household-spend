# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T1 WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in (114, 115, 116, 117, 118, 119, 120, 132, 133, 134, 135, 156, 157, 158, 216, 217, 218, 267, 268, 269, 270, 302, 303, 304, 319, 320, 321, 351, 352, 353, 423, 424, 425, 509, 510, 511, 548, 549, 550, 551, 552):
    cells = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(index, col)
        if isinstance(value, float):
            cells.append((col, value))
        elif isinstance(value, str) and value.strip():
            cells.append((col, value.replace("\n", " ").strip()[:36]))
    print(index, cells)
