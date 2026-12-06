# -*- coding: utf-8 -*-
import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\ba_cis02.xls")
print("sheets", book.sheet_names())
for name in book.sheet_names():
    sheet = book.sheet_by_name(name)
    print("---", name, sheet.nrows, sheet.ncols)
    for row in range(min(sheet.nrows, 25)):
        cells = []
        for col in range(min(sheet.ncols, 12)):
            value = sheet.cell_value(row, col)
            if value != "":
                cells.append(f"{col}:{value!r}"[:80])
        if cells:
            print(row, " | ".join(cells))
