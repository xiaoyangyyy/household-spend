import xlrd
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\au_states.xls")
for name in ("Table 13.9A", "Table 13.5", "Table 13.7", "Table 13.4"):
    sh = book.sheet_by_name(name)
    print("==", name, sh.nrows, sh.ncols)
    for r in range(4, 8):
        print(r, [str(sh.cell_value(r, c))[:32] for c in range(sh.ncols)])
print("---string cells in 13.3A data area---")
sh = book.sheet_by_name("Table 13.3A")
n = 0
for r in range(6, 930):
    for c in range(5, sh.ncols):
        if sh.cell_type(r, c) == xlrd.XL_CELL_TEXT and str(sh.cell_value(r, c)).strip():
            print(r, c, repr(sh.cell_value(r, c))[:40])
            n += 1
            if n > 15:
                break
    if n > 15:
        break
print("text cells shown", n)
