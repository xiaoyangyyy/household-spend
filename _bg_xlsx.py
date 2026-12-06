import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\bg_hh.xlsx", data_only=True)
print(wb.sheetnames)
for name in wb.sheetnames:
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for r in range(1, min(18, sh.max_row + 1)):
        vals = ["" if sh.cell(r, c).value is None else str(sh.cell(r, c).value)[:40] for c in range(1, min(8, sh.max_column + 1))]
        print(r, vals)
