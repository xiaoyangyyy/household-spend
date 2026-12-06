# -*- coding: utf-8 -*-
import xlrd

path = r"D:\555\household-spend\_probe\az\035_38en.xls"
book = xlrd.open_workbook(path)
print("sheets", book.sheet_names(), flush=True)
sheet = book.sheet_by_index(0)
print("rows", sheet.nrows, "cols", sheet.ncols, flush=True)
for row in range(min(18, sheet.nrows)):
    cells = []
    for col in range(min(8, sheet.ncols)):
        value = sheet.cell_value(row, col)
        if value != "":
            cells.append(f"{col}:{value}")
    if cells:
        print(row, " | ".join(cells)[:240])
