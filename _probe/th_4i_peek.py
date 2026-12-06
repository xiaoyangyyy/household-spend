# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archives = (
    ("i1", "4I_20230503191200_70345.rar"),
    ("i2", "4I_20230503191349_77628.rar"),
    ("i3", "4I_20230503191533_35367.rar"),
    ("i4", "4I_20230503191755_47369.rar"),
    ("i5", "4I_20230503192014_92209.rar"),
    ("i6", "4I_20230503192205_51044.rar"),
    ("i7", "4I_20230503192425_61053.rar"),
)
for folder, name in archives:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)

def show(folder, path):
    print("==", folder, path.name, flush=True)
    if path.suffix.lower() == ".xls":
        sheet = xlrd.open_workbook(path).sheet_by_index(0)
        print(" ".join(str(sheet.cell_value(0, 0)).split())[:100], "ncols", sheet.ncols, flush=True)
        for index in range(sheet.nrows):
            label = ""
            for col in range(3):
                value = str(sheet.cell_value(index, col)).strip()
                if value:
                    label = value
                    break
            if not label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
                continue
            numbers = [(col, sheet.cell_value(index, col)) for col in range(sheet.ncols) if isinstance(sheet.cell_value(index, col), float)]
            print(numbers, flush=True)
            return
    else:
        import openpyxl
        book = openpyxl.load_workbook(path, data_only=True)
        sheet = book.active
        print(str(sheet.cell(1, 1).value or "")[:100], "ncols", sheet.max_column, flush=True)
        for row in sheet.iter_rows(max_row=20, values_only=False):
            label = ""
            for cell in row[:3]:
                if isinstance(cell.value, str) and cell.value.strip():
                    label = cell.value.strip()
                    break
            if label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
                numbers = [(cell.column - 1, cell.value) for cell in row if isinstance(cell.value, (int, float))]
                print(numbers, flush=True)
                break
        book.close()

for folder in ("i7", "i1", "i2", "i3", "i4", "i5", "i6"):
    base = root / folder
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        stem = path.stem.lower().replace(" ", "")
        if stem.startswith("table6") or "6_64" in stem:
            show(folder, path)
