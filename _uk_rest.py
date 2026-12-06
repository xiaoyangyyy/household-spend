import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=True)
for name in ("4.2", "4.3"):
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for i, row in enumerate(sh.iter_rows(max_row=12, max_col=8, values_only=True), start=1):
        vals = ["" if v is None else str(v).replace("\n", " ")[:36] for v in row]
        print(i, vals)
