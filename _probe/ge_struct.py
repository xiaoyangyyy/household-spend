# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe\ge")
out = open(r"D:\555\household-spend\_probe\ge_struct.txt", "w", encoding="utf-8")

def cells(path, max_row=8):
    wb = openpyxl.load_workbook(root / path, data_only=False, read_only=False)
    sh = wb.active
    out.write(f"\nFILE {path} {sh.max_row}x{sh.max_column} fmt {sh.cell(4,2).number_format}\n")
    for r in range(1, sh.max_row + 1):
        vals = []
        for c in range(1, sh.max_column + 1):
            v = sh.cell(r, c).value
            if v is None or v == "":
                continue
            vals.append(f"{c}:{v}")
        if not vals:
            continue
        if r <= max_row or r > sh.max_row - 6 or (isinstance(sh.cell(r, 1).value, str) and sh.cell(r, 2).value is None and not str(sh.cell(r, 1).value).startswith("1.")):
            out.write(f"R{r} " + " || ".join(str(x)[:80] for x in vals) + "\n")
    wb.close()

cells("202.xlsx", 4)
cells("203.xlsx", 3)
cells("205.xlsx", 4)
cells("206.xlsx", 3)
cells("207.xlsx", 3)
cells("208.xlsx", 4)
cells("209.xlsx", 3)
out.close()
