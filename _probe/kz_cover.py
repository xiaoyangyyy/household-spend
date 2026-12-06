# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", data_only=True)
sheet = book["Мұқаба"]
for row in sheet.iter_rows(max_row=28, max_col=4, values_only=True):
    cells = [str(v).replace("\n", " ")[:120] for v in row if v not in (None, "")]
    if cells:
        print(" | ".join(cells))
print("--- 1.6 1.7 ---")
for name in ["1.6", "1.7"]:
    sheet = book[name]
    print("SHEET", name, sheet.max_row, sheet.max_column)
    for row in range(1, sheet.max_row + 1):
        bits = []
        for col in range(1, sheet.max_column + 1):
            value = sheet.cell(row, col).value
            if value not in (None, ""):
                bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:32]}")
        if bits:
            print(row, " | ".join(bits)[:200])
book.close()
