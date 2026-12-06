# -*- coding: utf-8 -*-
import zipfile

import xlrd

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 7_N.xls")][0])
book = xlrd.open_workbook(file_contents=raw)
sheet = book.sheet_by_index(0)
columns = [4, 7, 9, 11, 13, 15, 17, 19, 21, 23, 26]
for col in columns:
    parts = []
    for index in range(4, 13):
        value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
        if value and value not in {"Total", "Type of  Expenditure"}:
            parts.append(value)
    print(col, " | ".join(parts))
