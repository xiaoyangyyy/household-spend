import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\au_states.xls")
sh = book.sheet_by_name("Contents")
for r in range(sh.nrows):
    vals = [str(sh.cell_value(r, c)).strip() for c in range(sh.ncols)]
    if any(vals):
        print(r, vals)
print("---13.3A header---")
sh = book.sheet_by_name("Table 13.3A")
print("rows", sh.nrows, "cols", sh.ncols)
for r in range(6):
    print(r, [str(sh.cell_value(r, c))[:36] for c in range(sh.ncols)])
print("---tail---")
for r in range(sh.nrows - 8, sh.nrows):
    print(r, [str(sh.cell_value(r, c))[:36] for c in range(min(8, sh.ncols))])
