import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\au_states.xls")
print("sheets", book.sheet_names())
for name in book.sheet_names()[:4]:
    sh = book.sheet_by_name(name)
    print("==", name, sh.nrows, sh.ncols)
    for r in range(min(12, sh.nrows)):
        vals = [str(sh.cell_value(r, c))[:40] for c in range(min(8, sh.ncols))]
        print(r, vals)
