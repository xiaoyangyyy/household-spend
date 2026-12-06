# -*- coding: utf-8 -*-
import openpyxl
sh = openpyxl.load_workbook(r"D:\555\household-spend\_probe\ge\203en.xlsx", data_only=False).active
out = open(r"D:\555\household-spend\_probe\ge_en_notes.txt", "w", encoding="utf-8")
out.write(repr(sh.cell(1, 1).value) + "\n")
out.write("headers\n")
for c in range(1, sh.max_column + 1):
    v = sh.cell(2, c).value
    if v:
        out.write(f"{c} {v!r}\n")
for r in range(sh.max_row - 8, sh.max_row + 1):
    v = sh.cell(r, 1).value
    if v:
        out.write(f"R{r} {v!r}\n")
# where is x
from collections import Counter
cnt = Counter()
for r in range(1, sh.max_row + 1):
    for c in range(1, sh.max_column + 1):
        v = sh.cell(r, c).value
        if isinstance(v, str) and v.strip() in {"x", "X", "…", "..."}:
            cnt[f"{sh.cell(2,c).value!r} {v!r}"] += 1
for k, n in cnt.most_common():
    out.write(f"sym {n} {k}\n")
out.close()
