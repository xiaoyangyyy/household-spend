# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
path = r"D:\555\household-spend\_probe\th\Mm_20230503181722_35013.rar"
out = r"D:\555\household-spend\_probe\th\Mm"
subprocess.run([exe, "x", "-y", "-o" + out, path], check=True)
print("--- titles ---", flush=True)
import xlrd
root = Path(out)
for item in sorted((path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in {".xls", ".xlsx"}), key=lambda path: path.name):
    if item.suffix.lower() == ".xls":
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
    else:
        continue
    title = ""
    year = ""
    for index in range(min(sheet.nrows, 6)):
        for col in range(min(sheet.ncols, 3)):
            value = " ".join(str(sheet.cell_value(index, col)).split())
            if value.startswith("ตาราง") and not title:
                title = value
            if "พ.ศ" in value and not year:
                year = value
    print(item.name, sheet.ncols, sheet.nrows, flush=True)
    print(" ", title[:130], flush=True)
    if year:
        print(" ", year[:90], flush=True)
