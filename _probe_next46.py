# -*- coding: utf-8 -*-
from openpyxl import load_workbook

book = load_workbook(r"D:\555\household-spend\_probe\rw_eicv7_tables.xlsx", read_only=True, data_only=True)
sheet = book["Table of Contents"]
for row in sheet.iter_rows(values_only=True):
    text = " ".join(str(cell) for cell in row if cell)
    low = text.lower()
    if any(word in low for word in ("consum", "expend", "food", "coicop", "spend")):
        print(text)
book.close()
