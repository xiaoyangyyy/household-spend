# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 3_WK_67.xlsx", data_only=True)
sheet = book.active
print("dims", sheet.max_row, sheet.max_column)
for row in range(1, 16):
    for col in range(1, sheet.max_column + 1):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            print(f"R{row}C{col}", str(value).replace("\n", " ")[:70])
book.close()
