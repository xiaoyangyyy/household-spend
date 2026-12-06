import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\pt_hbs.xls")
print(book.sheet_names())
for name in book.sheet_names()[:6]:
    sh = book.sheet_by_name(name)
    print("==", name, sh.nrows, sh.ncols)
    for r in range(min(12, sh.nrows)):
        vals = []
        for c in range(min(6, sh.ncols)):
            value = sh.cell_value(r, c)
            vals.append("" if value == "" else str(value).replace("\n", " ")[:36])
        print(r + 1, vals)
