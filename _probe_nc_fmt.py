# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

path = Path(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires-detaillees.xls")
book = xlrd.open_workbook(path, formatting_info=True)
sheet = book.sheet_by_name("CSP")
for row, col in ((8, 1), (141, 1), (8, 0)):
    cell = sheet.cell(row, col)
    xf = book.xf_list[cell.xf_index]
    fmt = book.format_map[xf.format_key]
    print(row, col, cell.value, "fmt", fmt.format_str, flush=True)

key = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires.xls"), formatting_info=True)
lieux = key.sheet_by_name("lieux d'achat")
print("LIEUX ncols", lieux.ncols, flush=True)
for row in (5, 8, 22, 23, 24, 25, 26, 27, 28):
    bits = []
    for col in range(lieux.ncols):
        value = lieux.cell_value(row, col)
        if value != "":
            bits.append(f"{col}:{str(value)[:40]}")
    print(row, " | ".join(bits), flush=True)
cell = lieux.cell(55, 1)
xf = key.xf_list[cell.xf_index]
fmt = key.format_map[xf.format_key]
print("zero fmt", cell.value, fmt.format_str, flush=True)

age = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires-agregrees.xls"), formatting_info=True).sheet_by_name("Communauté d'appartenance")
print("COMM row7", flush=True)
for col in range(age.ncols):
    value = age.cell_value(7, col)
    if value != "":
        print(" ", col, value, flush=True)
print("row5", [age.cell_value(5, c) for c in range(age.ncols) if age.cell_value(5, c) != ""], flush=True)
