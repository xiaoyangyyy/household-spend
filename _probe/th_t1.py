# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

import openpyxl

src = Path(r"D:\555\household-spend\_probe\th\ye")
if not any(src.glob("*.xlsx")):
    zipfile.ZipFile(r"D:\555\household-spend\_probe\th\YE_20250619101248_63224.zip").extractall(src)
book = openpyxl.load_workbook(src / "Table 1_WK_67.xlsx", data_only=True)
sheet = book.active
print("dims", sheet.max_row, sheet.max_column)
for row in range(1, 12):
    for col in range(1, sheet.max_column + 1):
        value = sheet.cell(row, col).value
        if value not in (None, ""):
            print(f"R{row}C{col}", str(value).replace("\n", " ")[:90])
print("--- last ---")
for row in range(sheet.max_row - 6, sheet.max_row + 1):
    value = sheet.cell(row, 1).value
    print(row, str(value).replace("\n", " ")[:140] if value else "")
book.close()
