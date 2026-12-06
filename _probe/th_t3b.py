# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 3_WK_67.xlsx", data_only=True)
sheet = book.active
for row in range(15, 40):
    label = sheet.cell(row, 1).value
    total = sheet.cell(row, 7).value
    print(row, repr(label)[:50] if label else None, total)
print("--- tail ---")
for row in range(sheet.max_row - 12, sheet.max_row + 1):
    parts = []
    for col in range(1, 25):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            parts.append(value.replace("\n", " ").strip()[:80])
    if parts:
        print(row, " || ".join(parts)[:220])
book.close()
