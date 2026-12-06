# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", data_only=True)
for name in ["1.1 ", "1.2 ", "1.3", "1.4", "1.5", "1.6", "1.7"]:
    sheet = book[name]
    print("===", repr(name), sheet.max_row, sheet.max_column)
    for row in range(1, 8):
        for col in range(1, sheet.max_column + 1):
            value = sheet.cell(row, col).value
            if value not in (None, ""):
                print(f"R{row}C{col}", str(value).replace("\n", " ")[:90])
    print("--- tail ---")
    for row in range(sheet.max_row - 3, sheet.max_row + 1):
        value = sheet.cell(row, 1).value
        if value:
            print(row, str(value).replace("\n", " ")[:160])
book.close()
