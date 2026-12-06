import openpyxl
from pathlib import Path

book = openpyxl.load_workbook(Path(r"D:\555\household-spend\_probe\uk_fs.xlsx"), read_only=True, data_only=True)
sheet = book["A1"]
for i, row in enumerate(sheet.iter_rows(max_row=30, values_only=True)):
    vals = list(row)
    if any(c is not None and str(c).strip() for c in vals):
        print(i, vals)
print("--- tail")
rows = list(sheet.iter_rows(values_only=True))
print("nrows", len(rows), "ncols", max(len(r) for r in rows))
for i in range(len(rows) - 1, max(0, len(rows) - 25), -1):
    vals = list(rows[i])
    if any(c is not None and str(c).strip() for c in vals):
        print(i, [c for c in vals if c is not None][:4])
