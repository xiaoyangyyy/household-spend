import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", read_only=True, data_only=True)
for name in ("A6", "3.1", "3.2", "4.1", "A2"):
    sh = wb[name]
    print("==", name)
    for i, row in enumerate(sh.iter_rows(max_row=12, values_only=True)):
        vals = ["" if c is None else str(c).replace("\n", " ")[:28] for c in row[:12]]
        print(i, vals)
    print("...")
    rows = list(sh.iter_rows(min_row=12, max_row=16, values_only=True))
    for i, row in enumerate(rows, start=12):
        vals = ["" if c is None else str(c).replace("\n", " ")[:24] for c in row[:8]]
        print(i, vals)
wb.close()
