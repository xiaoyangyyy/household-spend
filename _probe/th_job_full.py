# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
files = {
    "ug2": "Table 7_GB.xls",
    "ug4": "Table 7_N.xls",
    "k2": "Table 7.xls",
    "k5": "Table 7.xls",
    "k6": "Table 7.xls",
}
for folder, name in files.items():
    sheet = xlrd.open_workbook(next(path for path in (root / folder).rglob(name) if path.is_file())).sheet_by_index(0)
    print("====", folder, flush=True)
    cols = range(sheet.ncols)
    for col in cols:
        parts = []
        for index in range(4, 12):
            value = str(sheet.cell_value(index, col)).strip()
            if value and not value[:1].isascii():
                parts.append(value)
        if parts:
            print(col, " || ".join(parts), flush=True)
    for index in range(sheet.nrows):
        value = " ".join(str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).split())
        if value.startswith("1/"):
            print("NOTE", value[:120], flush=True)
