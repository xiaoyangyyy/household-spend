import openpyxl
from pathlib import Path

book = openpyxl.load_workbook(Path(r"D:\555\household-spend\_probe\uk_fs.xlsx"), read_only=True, data_only=True)
sheet = book["A1"]
found = 0
for excel_row, row in enumerate(sheet.iter_rows(values_only=False), start=1):
    cells = list(row)
    for c in (6, 7):
        cell = cells[c]
        value = cell.value
        if isinstance(value, (int, float, str)) or value is None:
            continue
        print(excel_row, c, type(value).__name__, value, flush=True)
        found += 1
        if found > 15:
            break
    if found > 15:
        break
print("found", found)
