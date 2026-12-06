# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

folder = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 6_WK_66.xlsx"))
book = openpyxl.load_workbook(folder, data_only=True)
sheet = book.active
print("food-ish")
for row in range(12, 20):
    label = sheet.cell(row, 1).value
    print(row, repr(str(label)[:70]) if label else None, sheet.cell(row, 5).value)
print("--- notes ---")
for row in range(sheet.max_row - 8, sheet.max_row + 1):
    value = sheet.cell(row, 1).value
    if isinstance(value, str) and value.strip():
        print(row, value.replace("\n", " ")[:180])
book.close()

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 7_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=True)
sheet = book.active
print("t7 dims", sheet.max_row, sheet.max_column)
for row in range(14, 22):
    bits = []
    for col in range(1, sheet.max_column + 1):
        value = sheet.cell(row, col).value
        if isinstance(value, (int, float)):
            bits.append(f"{col}:{value}")
        elif isinstance(value, str) and col == 1:
            bits.append("1:" + value.replace("\n", " ")[:40])
    if bits:
        print(row, " | ".join(bits)[:240])
book.close()
