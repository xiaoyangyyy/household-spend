import openpyxl
from pathlib import Path

book = openpyxl.load_workbook(Path(r"D:\555\household-spend\_probe\uk_fs.xlsx"), read_only=True, data_only=True)
sheet = book["A1"]
for excel_row, row in enumerate(sheet.iter_rows(values_only=True), start=1):
    cells = list(row)
    for c in (6, 7):
        value = cells[c] if c < len(cells) else None
        if isinstance(value, str) and value.strip() in {":", ""}:
            if value.strip() == ":":
                print(excel_row, cells[:10])
