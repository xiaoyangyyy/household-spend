# -*- coding: utf-8 -*-
from openpyxl import load_workbook

book = load_workbook(r"D:\555\household-spend\_probe\rw_eicv7_poverty.xlsx", data_only=True)
sheet = book["Table 5.3."]
for row in sheet.iter_rows(values_only=True):
    cells = [cell for cell in row if cell is not None]
    if cells:
        print(cells, flush=True)
