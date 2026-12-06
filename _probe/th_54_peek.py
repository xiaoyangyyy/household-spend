# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\y54n\table1.xlsx", read_only=True, data_only=True)
for sheet in book.worksheets:
    print("====", sheet.title)
    for index, row in enumerate(sheet.iter_rows(values_only=True)):
        cells = ["" if value is None else str(value).replace("\n", " ") for value in row]
        if any(cell.strip() for cell in cells):
            print(index, cells[:8])
        if index >= 18:
            break
