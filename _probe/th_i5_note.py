# -*- coding: utf-8 -*-
from pathlib import Path

import openpyxl

book = openpyxl.load_workbook(next(path for path in Path(r"D:\555\household-spend\_probe\th\i5").rglob("Table 7_GB_64.xlsx") if path.is_file()), data_only=True)
sheet = book.active
for row in sheet.iter_rows(min_row=max(1, sheet.max_row - 12), max_col=3, values_only=True):
    for value in row:
        text = " ".join(str(value or "").split())
        if text.startswith("1/") or "ประมง" in text:
            print(text[:140])
book.close()
