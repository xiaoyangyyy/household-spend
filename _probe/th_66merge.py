# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 6_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=False)
sheet = book.active
print("fmt", sheet.cell(12, 5).number_format, sheet.cell(17, 5).number_format)
for row in range(12, 28):
    bits = []
    for col in range(1, 6):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:55]}")
    print(row, " | ".join(bits))
print("--- merges", len(sheet.merged_cells.ranges))
for merge in list(sheet.merged_cells.ranges)[:15]:
    print(merge)
book.close()
