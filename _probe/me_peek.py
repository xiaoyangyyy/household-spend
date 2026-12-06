# -*- coding: utf-8 -*-
import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\me_hbs.xls")
out = open(r"D:\555\household-spend\_probe\me_peek.txt", "w", encoding="utf-8")
out.write("sheets " + " | ".join(book.sheet_names()) + "\n")
for name in book.sheet_names():
    sh = book.sheet_by_name(name)
    out.write(f"\n== {name} {sh.nrows}x{sh.ncols}\n")
    for r in range(min(sh.nrows, 35)):
        cells = []
        for c in range(min(sh.ncols, 8)):
            v = sh.cell_value(r, c)
            if v == "":
                continue
            cells.append(f"{c}:{v}")
        if cells:
            out.write(f"R{r} " + " || ".join(str(x)[:90] for x in cells) + "\n")
out.close()
print("ok")
