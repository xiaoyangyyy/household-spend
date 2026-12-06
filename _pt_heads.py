import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\pt_hbs.xls")
for name in ("T.3", "T.4", "T.5", "T.6", "T.7"):
    sh = book.sheet_by_name(name)
    print("==", name)
    for r in range(3, 8):
        vals = [sh.cell_value(r, c) for c in range(sh.ncols)]
        print(r + 1, vals)
