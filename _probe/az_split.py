# -*- coding: utf-8 -*-
import xlrd

sheet = xlrd.open_workbook(r"D:\555\household-spend\_probe\az\033_34en.xls").sheet_by_index(0)
for index in range(16, 26):
    cells = []
    for col in range(min(6, sheet.ncols)):
        value = str(sheet.cell_value(index, col)).strip()
        if value:
            cells.append(f"{col}:{value[:40]}")
    print(index, " | ".join(cells), flush=True)
print("--- full names ---", flush=True)
for name in ("e003en.xls", "030en.xls", "032en.xls"):
    sheet = xlrd.open_workbook(r"D:\555\household-spend\_probe\az\\" + name).sheet_by_index(0)
    print(name, flush=True)
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 1)).strip()
        if label and not label[:1].isdigit():
            print(repr(label), flush=True)
