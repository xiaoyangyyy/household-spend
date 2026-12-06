import openpyxl
from pathlib import Path

book = openpyxl.load_workbook(Path(r"D:\555\household-spend\_probe\uk_fs.xlsx"), read_only=True, data_only=True)
sheet = book["A1"]
n = 0
for excel_row, row in enumerate(sheet.iter_rows(values_only=True), start=1):
    cells = list(row)
    blob = " ".join(str(c) for c in cells if c is not None)
    if "[" in blob or "~" in blob:
        print(excel_row, cells[:10], flush=True)
        n += 1
        if n >= 12:
            break
print("shown", n)
