# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", data_only=False)
sheet = book["1.3"]
print("1.3 fmt", sheet.cell(7, 2).number_format, sheet.cell(7, 2).value)
print("--- extra headers ---")
for name in ["1.3", "1.4", "1.5"]:
    sheet = book[name]
    print("SHEET", name)
    for col in range(8, sheet.max_column + 1):
        bits = []
        for row in range(4, 7):
            value = sheet.cell(row, col).value
            if value not in (None, ""):
                bits.append(str(value).replace("\n", " ")[:40])
        print(col, " / ".join(bits))
print("--- 1.3 row labels ---")
sheet = book["1.3"]
for row in range(6, 40):
    value = sheet.cell(row, 1).value
    if value not in (None, ""):
        print(row, str(value).replace("\n", " ")[:80])
print("--- 1.5 blocks ---")
sheet = book["1.5"]
count = 0
for row in range(1, sheet.max_row + 1):
    value = sheet.cell(row, 1).value
    if isinstance(value, str) and (value.startswith("1.") or "Барлығы" in value or "қала" in value.casefold() or "ауыл" in value.casefold() or "дециль" in value.casefold() or "тоқсан" in value.casefold()):
        print(row, str(value).replace("\n", " ")[:90])
        count += 1
        if count > 25:
            break
print("--- 1.6 format ---")
sheet = book["1.6"]
print(sheet.cell(6, 2).number_format, sheet.cell(6, 2).value)
book.close()
