# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", data_only=True)
for name in ["1.1 ", "1.3", "1.4", "1.5"]:
    sheet = book[name]
    print("===", name)
    for row in range(1, sheet.max_row + 1):
        label = sheet.cell(row, 1).value
        amount = sheet.cell(row, 2).value
        if isinstance(label, str) and amount in (None, ""):
            print(row, label.replace("\n", " ")[:100])
book.close()
