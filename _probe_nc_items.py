# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")
book = xlrd.open_workbook(folder / "bdf2019-depenses-monetaires-detaillees.xls")
sheet = book.sheet_by_name("Age personne de référence")
print("DETAIL LABELS", flush=True)
for row in range(8, sheet.nrows):
    label = str(sheet.cell_value(row, 0)).strip()
    if label:
        print(f"{row} {label}", flush=True)

print("---- LIEUX ALL LABELS ----", flush=True)
key = xlrd.open_workbook(folder / "bdf2019-depenses-monetaires.xls")
lieux = key.sheet_by_name("lieux d'achat")
for row in range(lieux.nrows):
    bits = []
    for col in range(lieux.ncols):
        value = lieux.cell_value(row, col)
        if value != "":
            bits.append(f"{col}:{value}")
    if bits and (row < 9 or row > 28 or any(str(lieux.cell_value(row, 0)).lower().startswith(("unité", "total", "ensemble", "type", "dépense", "part")) for _ in [0])):
        print(row, " || ".join(str(b)[:55] for b in bits[:6]), flush=True)

print("---- FOOD HEAD ----", flush=True)
food = key.sheet_by_name("alimentaire")
for row in range(5, 9):
    bits = [f"{col}:{food.cell_value(row, col)}" for col in range(food.ncols) if food.cell_value(row, col) != ""]
    print(row, " || ".join(str(b)[:50] for b in bits), flush=True)
print("---- NONFOOD HEAD ----", flush=True)
other = key.sheet_by_name("non alimentaires")
for row in range(5, 9):
    bits = [f"{col}:{other.cell_value(row, col)}" for col in range(other.ncols) if other.cell_value(row, col) != ""]
    print(row, " || ".join(str(b)[:50] for b in bits), flush=True)
print("---- AUTO PRODUCTS ----", flush=True)
auto = xlrd.open_workbook(folder / "bdf2019-autoconsommation.xls")
age = auto.sheet_by_name("Age personne de référence")
for row in range(8, 20):
    print(row, age.cell_value(row, 0), age.cell_value(row, 6), flush=True)
print("per hh", flush=True)
for row in range(23, 38):
    print(row, age.cell_value(row, 0), age.cell_value(row, 1), flush=True)
