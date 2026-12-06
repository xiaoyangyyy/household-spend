import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\pt_hbs.xls")
idx = book.sheet_by_name("Indice")
for r in range(idx.nrows):
    print(idx.cell_value(r, 0)[:140])
print("--- headers ---")
for name in book.sheet_names():
    if name == "Indice":
        continue
    sh = book.sheet_by_name(name)
    title = str(sh.cell_value(0, 0)).replace("\n", " ")
    print(name, sh.nrows, sh.ncols, "|", title[:110])
