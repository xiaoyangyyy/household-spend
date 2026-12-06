# -*- coding: utf-8 -*-
import json
import xlrd
from pathlib import Path

book = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\bdf2019-depenses-monetaires-agregrees.xls"))
sheet = book.sheet_by_name("Taille du ménage")
print("ncols", sheet.ncols, "nrows", sheet.nrows)
for row in range(5, 9):
    bits = []
    for col in range(sheet.ncols):
        value = sheet.cell_value(row, col)
        if value != "":
            bits.append(f"{col}:{value}")
    print(row, " | ".join(str(b)[:50] for b in bits))

# share duplicate categories
from collections import Counter
counts = Counter()
with Path(r"D:\555\household-spend\nc_bdf2019_share.jsonl").open(encoding="utf-8") as handle:
    for line in handle:
        record = json.loads(line)
        if record["table"] == "LIEU-detail":
            counts[record["category"].split(",")[0]] += 1
print("detail products", len(counts), "max cols", max(counts.values()))
dups = [name for name, count in counts.items() if count > 11]
print("dup products", dups)
