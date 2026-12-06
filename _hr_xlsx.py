import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\hr_hbs.xlsx", data_only=True, read_only=True)
print(wb.sheetnames)
for name in wb.sheetnames[:8]:
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for i, row in enumerate(sh.iter_rows(max_row=12, max_col=8, values_only=True), start=1):
        vals = ["" if v is None else str(v).replace("\n", " ")[:36] for v in row]
        print(i, vals)
