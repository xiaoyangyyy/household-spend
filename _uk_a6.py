import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", read_only=True, data_only=True)
for name in ("A6", "3.1", "3.2"):
    sh = wb[name]
    row1 = next(sh.iter_rows(min_row=2, max_row=2, values_only=True))
    print(name, row1[0])
    headers = list(sh.iter_rows(min_row=6, max_row=8, values_only=True))
    print(" cols", sh.max_column)
    last = [headers[0][-4:], headers[1][-4:], headers[2][-4:]]
    print(" tail", last)
wb.close()
sh = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", read_only=True, data_only=True)["A6"]
for i, row in enumerate(sh.iter_rows(min_row=18, max_row=28, values_only=True), start=18):
    vals = ["" if c is None else str(c).replace("\n", " ")[:30] for c in row[:8]]
    print(i, vals)
sh.close() if hasattr(sh, "close") else None
