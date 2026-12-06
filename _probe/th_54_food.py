# -*- coding: utf-8 -*-
import zipfile

import xlrd

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 7_N.xls")][0])
book = xlrd.open_workbook(file_contents=raw)
sheet = book.sheet_by_index(0)
for index in range(sheet.nrows):
    label = " ".join(str(sheet.cell_value(index, col)).strip() for col in range(4))
    if "อาหาร และเครื่องดื่ม" in label or label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
        print(index, label[:50], [sheet.cell_value(index, col) for col in (4, 7, 15, 26)])
