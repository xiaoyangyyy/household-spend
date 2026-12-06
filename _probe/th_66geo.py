# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 7_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=True)
sheet = book.active
cols = [5, 6, 7, 8, 10, 12, 14, 16, 18, 20, 22, 24, 27]
for col in cols:
    parts = []
    for row in range(5, 16):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            text = value.replace("\n", " ").strip()
            if any("\u0e00" <= ch <= "\u0e7f" for ch in text):
                parts.append(text)
    print(col, " / ".join(parts)[:160])
print("--- note ---")
for row in range(110, sheet.max_row + 1):
    value = sheet.cell(row, 1).value
    if isinstance(value, str) and "หมายเหตุ" in value:
        print(value.replace("\n", " ")[:200])
book.close()

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 6_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=True)
sheet = book.active
for row in range(140, sheet.max_row + 1):
    for col in range(1, 10):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and "หมายเหตุ" in value:
            print("t6", row, col, value.replace("\n", " ")[:200])
book.close()
