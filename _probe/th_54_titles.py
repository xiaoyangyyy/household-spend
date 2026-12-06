# -*- coding: utf-8 -*-
import zipfile
from io import BytesIO

import openpyxl
import xlrd

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    for name in archive.namelist():
        raw = archive.read(name)
        title = ""
        if name.endswith(".xlsx"):
            book = openpyxl.load_workbook(BytesIO(raw), read_only=True, data_only=True)
            sheet = book.worksheets[0]
            for row in sheet.iter_rows(max_row=2, values_only=True):
                title = next((str(value) for value in row if value), "")
                if title:
                    break
        elif name.endswith(".xls"):
            book = xlrd.open_workbook(file_contents=raw)
            sheet = book.sheet_by_index(0)
            for index in range(min(2, sheet.nrows)):
                values = [str(sheet.cell_value(index, col)) for col in range(min(4, sheet.ncols))]
                title = next((value for value in values if value.strip()), "")
                if title:
                    break
        print(name.split("/")[-1], "|", title[:110])
