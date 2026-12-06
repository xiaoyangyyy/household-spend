import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\au_states.xls")
sh = book.sheet_by_name("Table 13.4")
for r in range(4, sh.nrows):
    vals = [str(sh.cell_value(r, c))[:28] for c in range(min(6, sh.ncols))]
    if any(v.strip() for v in vals):
        print(r, vals)
