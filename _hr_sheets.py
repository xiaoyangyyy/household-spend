import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\hr_hbs.xlsx", data_only=True, read_only=True)
for name in ("2.1.", "2.2.", "3.1.", "4.1.", "4.2.", "4.3."):
    sh = wb[name]
    print("==", name, sh.max_row, sh.max_column)
    for i, row in enumerate(sh.iter_rows(max_row=8, max_col=6, values_only=True), start=1):
        vals = ["" if v is None else str(v).replace("\n", " ")[:42] for v in row]
        print(i, vals)
print("--- 1.1 labels ---")
sh = wb["1.1."]
rows = list(sh.iter_rows(max_col=4, values_only=True))
for i, row in enumerate(rows, start=1):
    left = [v for v in row[:3] if v not in (None, "")]
    if left:
        print(i, [str(v).replace("\n", " ")[:50] for v in left])
print("years", [v for v in rows[7] if v not in (None, "")])
