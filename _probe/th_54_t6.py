# -*- coding: utf-8 -*-
import zipfile
from io import BytesIO

import openpyxl

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 6_N.xlsx")][0])
book = openpyxl.load_workbook(BytesIO(raw), read_only=True, data_only=True)
sheet = book.worksheets[0]
for index, row in enumerate(sheet.iter_rows(values_only=True)):
    cells = ["" if value is None else str(value).replace("\n", " ")[:40] for value in row]
    if any(cell.strip() for cell in cells):
        print(index, cells[:10])
    if index >= 22:
        break
