# -*- coding: utf-8 -*-
import sys
import openpyxl
from pathlib import Path

sys.stdout = open(r"D:\555\household-spend\_probe\ge_peek.txt", "w", encoding="utf-8")
root = Path(r"D:\555\household-spend\_probe\ge")

def dump(name, limit=45):
    path = root / name
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    print("FILE", name, "sheets", wb.sheetnames, "size", path.stat().st_size, flush=True)
    for sheet in wb.sheetnames:
        sh = wb[sheet]
        print("---", sheet, flush=True)
        n = 0
        for row in sh.iter_rows(values_only=True):
            n += 1
            if n > limit:
                break
            cells = []
            for c in row:
                if c is None or c == "":
                    cells.append("")
                else:
                    cells.append(str(c).replace("\n", " | "))
            if any(cells):
                print(n, " | ".join(cells), flush=True)
    wb.close()

dump("204.xlsx")
print("======== 201", flush=True)
dump("201.xlsx", 20)
print("======== 202", flush=True)
dump("202.xlsx", 18)
print("======== 203", flush=True)
dump("203.xlsx", 16)
