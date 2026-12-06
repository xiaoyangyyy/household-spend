import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", read_only=True, data_only=True)
for name in ("A2", "A3", "A6", "3.1", "3.2", "4.1"):
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for i, row in enumerate(sh.iter_rows(max_row=8, values_only=True)):
        vals = [str(c)[:36] if c is not None else "" for c in row[:8]]
        print(i, vals)
wb.close()
