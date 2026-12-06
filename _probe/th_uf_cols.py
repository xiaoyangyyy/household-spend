# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
for folder, name in (("uf1", "Table 7.xls"), ("uf2", "table7.xls"), ("uf4", "table7.xls"), ("uf5", "Table 7_S.xls")):
    sheet = xlrd.open_workbook(next(item for item in (root / folder).rglob(name) if item.is_file())).sheet_by_index(0)
    found = []
    for col in range(sheet.ncols):
        for index in range(4, 12):
            value = str(sheet.cell_value(index, col))
            if "เชิงเศรษฐกิจ" in value or "ประมง" in value:
                found.append((col, value.strip()[:20]))
                break
    print(folder, sheet.ncols, found)
