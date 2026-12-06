import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=True)
sh = wb["4.1"]
print("4.1", sh.max_row, sh.max_column)
for i, row in enumerate(sh.iter_rows(max_row=30, max_col=12, values_only=True), start=1):
    vals = ["" if v is None else str(v)[:28] for v in row]
    print(i, vals)
print("--- A2 ---")
sh = wb["A2"]
print("A2", sh.max_row, sh.max_column)
for i, row in enumerate(sh.iter_rows(max_row=20, max_col=10, values_only=True), start=1):
    vals = ["" if v is None else str(v)[:28] for v in row]
    print(i, vals)
