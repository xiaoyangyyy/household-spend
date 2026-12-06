# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

path = next(Path(r"D:\555\household-spend\_probe\th\y66").rglob("Table 7_WK_66.xlsx"))
book = openpyxl.load_workbook(path, data_only=True)
sheet = book.active
for col in (6, 7):
    print("COL", col)
    for row in range(1, sheet.max_row + 1):
        value = sheet.cell(row, col).value
        if isinstance(value, str) and value.strip():
            print(row, value.replace("\n", " ")[:80])
book.close()
