# -*- coding: utf-8 -*-
import openpyxl
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe\ge")
out = open(r"D:\555\household-spend\_probe\ge_notes.txt", "w", encoding="utf-8")
for name in ["201.xlsx", "204.xlsx", "203.xlsx", "209.xlsx"]:
    sh = openpyxl.load_workbook(root / name, data_only=False).active
    out.write(f"\n== {name} ==\n")
    out.write("A1 " + repr(sh.cell(1, 1).value) + "\n")
    out.write("B1 " + repr(sh.cell(1, 2).value) + "\n")
    tokens = {}
    years = []
    for r in range(1, sh.max_row + 1):
        a = sh.cell(r, 1).value
        if isinstance(a, (int, float)) and 1990 < a < 2100:
            years.append(int(a))
        for c in range(1, sh.max_column + 1):
            v = sh.cell(r, c).value
            if isinstance(v, str) and not any(ch.isdigit() for ch in v[:3]):
                key = v.strip()
                if key in {"…", "...", "x", "X", "-"} or key.startswith(("*", "**", "...", "წყარო")):
                    tokens.setdefault(repr(v), 0)
                    tokens[repr(v)] += 1
    out.write("years " + str(years) + "\n")
    for k, n in tokens.items():
        out.write(f"tok {n} {k}\n")
    if name == "203.xlsx":
        # year row positions
        for r in range(1, sh.max_row + 1):
            a = sh.cell(r, 1).value
            if isinstance(a, (int, float)) and 1990 < a < 2100:
                out.write(f"yearrow {r} {int(a)} next {sh.cell(r+1,1).value}\n")
out.close()
