# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 1_WK_67.xlsx", data_only=True)
sheet = book.active
cell = sheet.cell(11, 2)
print("fmt", cell.number_format, cell.value)
for row in range(11, 104):
    label = sheet.cell(row, 1).value
    value = sheet.cell(row, 2).value
    if not isinstance(label, str):
        continue
    if value in (None, ""):
        print("NOVAL", row, repr(label[:80]))
book.close()
