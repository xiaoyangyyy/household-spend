import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=True)
sh = wb["A2"]
print("A2", sh.max_row, sh.max_column)
for i, row in enumerate(sh.iter_rows(max_row=14, values_only=True), start=1):
    vals = ["" if v is None else str(v).replace("\n", " ")[:22] for v in row]
    print(i, vals)
print("--- tail ---")
rows = list(sh.iter_rows(min_row=70, values_only=True))
for i, row in enumerate(rows, start=70):
    vals = ["" if v is None else str(v).replace("\n", " ")[:40] for v in row[:6]]
    if any(vals):
        print(i, vals)
print("--- A3 title ---")
sh = wb["A3"]
print("A3", sh.max_row, sh.max_column)
for i, row in enumerate(sh.iter_rows(max_row=14, values_only=True), start=1):
    vals = ["" if v is None else str(v).replace("\n", " ")[:22] for v in row]
    print(i, vals)
print("--- 4.1 years ---")
sh = wb["4.1"]
for i, row in enumerate(sh.iter_rows(min_row=1, max_row=8, values_only=True), start=1):
    print(i, ["" if v is None else str(v)[:40] for v in row])
print("--- 4.1 tail ---")
rows = list(sh.iter_rows(min_row=55, values_only=True))
for i, row in enumerate(rows, start=55):
    vals = ["" if v is None else str(v).replace("\n", " ")[:50] for v in row[:4]]
    if any(vals):
        print(i, vals)
