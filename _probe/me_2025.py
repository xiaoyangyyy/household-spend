# -*- coding: utf-8 -*-
import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\me_hbs.xls")
out = open(r"D:\555\household-spend\_probe\me_2025.txt", "w", encoding="utf-8")
for name in ("2021", "2025"):
    sh = book.sheet_by_name(name)
    out.write(f"\n== {name} {sh.nrows}x{sh.ncols}\n")
    for r in range(sh.nrows):
        cells = []
        for c in range(sh.ncols):
            v = sh.cell_value(r, c)
            if v == "":
                continue
            cells.append(f"{c}:{v}")
        if cells:
            out.write(f"R{r} " + " || ".join(str(x).replace("\n", " ")[:100] for x in cells) + "\n")
out.close()
print("ok")
