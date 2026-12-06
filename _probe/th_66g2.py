# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 7_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=False)
sheet = book.active
for row in range(5, 16):
    bits = []
    for col in range(5, 29):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            bits.append(f"{col}:{value.replace(chr(10), ' ').strip()[:28]}")
    if bits:
        print(row, " | ".join(bits))
print("merges touching 6-7")
for merge in sheet.merged_cells.ranges:
    if merge.min_col <= 7 and merge.max_col >= 6 and merge.min_row <= 15:
        print(merge)
book.close()
