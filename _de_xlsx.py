import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\de_lwr.xlsx", data_only=True, read_only=True)
print(wb.sheetnames)
for name in wb.sheetnames[:8]:
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for i, row in enumerate(sh.iter_rows(max_row=10, max_col=6, values_only=True), start=1):
        vals = ["" if v is None else str(v).replace("\n", " ")[:40] for v in row]
        print(i, vals)
