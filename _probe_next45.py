# -*- coding: utf-8 -*-
from openpyxl import load_workbook

for path in (
    r"D:\555\household-spend\_probe\rw_eicv7_tables.xlsx",
    r"D:\555\household-spend\_probe\kw_hies_2019.xlsx",
):
    book = load_workbook(path, read_only=True, data_only=True)
    print("\n====", path, book.sheetnames[:20], flush=True)
    sheet = book[book.sheetnames[0]]
    for index, row in enumerate(sheet.iter_rows(max_row=8, values_only=True)):
        print(index, row[:8])
    book.close()
