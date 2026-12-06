# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", data_only=True)
for name, rows in [("1.3", range(68, 76)), ("1.4", range(135, 145)), ("1.5", range(68, 76))]:
    sheet = book[name]
    print("===", name)
    for row in rows:
        bits = []
        for col in range(1, sheet.max_column + 1):
            value = sheet.cell(row, col).value
            if value not in (None, ""):
                bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:36]}")
        print(row, " | ".join(bits)[:220])
book.close()
