# -*- coding: utf-8 -*-
import openpyxl

book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 1_WK_67.xlsx", data_only=True)
sheet = book.active
for row in range(104, 109):
    parts = []
    for col in range(1, 26):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            parts.append(value.replace("\n", " ").strip())
    print(row, " || ".join(parts)[:400])
book.close()
book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\th\ye\Table 2_WK_67.xlsx", data_only=True)
sheet = book.active
print("t2", sheet.max_row, sheet.max_column)
for row in range(1, 12):
    bits = []
    for col in range(1, sheet.max_column + 1):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            text = str(value).replace("\n", " ")[:40]
            bits.append(f"{col}:{text}")
    if bits:
        print(row, " | ".join(bits)[:260])
book.close()
