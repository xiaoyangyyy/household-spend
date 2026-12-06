# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
for folder, name in (("ug2", "Table 7_GB.xls"), ("ug3", "Table7.xls"), ("ug5", "Table 7.xls"), ("ug6", "Table 7_S.xls")):
    sheet = xlrd.open_workbook(next(item for item in (root / folder).rglob(name) if item.is_file())).sheet_by_index(0)
    bits = []
    for col in (11, 15, 17, 26):
        parts = [str(sheet.cell_value(index, col)).strip() for index in range(4, 12)]
        text = " ".join(part for part in parts if part and not part[:1].isascii())
        bits.append((col, text[:28]))
    print(folder, sheet.ncols, bits)
