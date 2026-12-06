# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe\th\y66")
files = list(folder.rglob("Table 6_WK_66.xlsx")) + list(folder.rglob("Table 7_WK_66.xlsx"))
for path in files:
    book = openpyxl.load_workbook(path, data_only=True)
    sheet = book.active
    print("===", path.name, sheet.max_row, sheet.max_column)
    for row in range(1, 14):
        bits = []
        for col in range(1, sheet.max_column + 1):
            value = sheet.cell(row, col).value
            if value not in (None, ""):
                bits.append(f"{col}:{str(value).replace(chr(10), ' ')[:36]}")
        if bits:
            print(row, " | ".join(bits)[:240])
    book.close()
