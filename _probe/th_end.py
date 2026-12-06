# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 1_WK_67.xlsx", data_only=True)
sheet = book.active
last = 0
for row in range(1, sheet.max_row + 1):
    if any(sheet.cell(row, col).value not in (None, "") for col in range(1, 26)):
        last = row
print("last", last)
for row in range(max(1, last - 15), last + 1):
    bits = []
    for col in range(1, 26):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:60]}")
    print(row, " | ".join(bits)[:220])
book.close()
