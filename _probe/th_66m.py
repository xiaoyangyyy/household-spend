# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 7_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=False)
sheet = book.active
for row in range(1, 16):
    bits = []
    for col in (5, 6, 7):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:40]}")
    print(row, bits)
print("--- all merges row<16 ---")
for merge in sorted(sheet.merged_cells.ranges, key=lambda item: (item.min_row, item.min_col)):
    if merge.min_row < 16:
        print(merge)
book.close()
