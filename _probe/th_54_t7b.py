# -*- coding: utf-8 -*-
import zipfile

import xlrd

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 7_N.xls")][0])
book = xlrd.open_workbook(file_contents=raw)
sheet = book.sheet_by_index(0)
print("ncols", sheet.ncols, "nrows", sheet.nrows)
for index in range(4, 16):
    cells = []
    for col in range(sheet.ncols):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value:
            cells.append((col, value[:40]))
    print(index, cells)
