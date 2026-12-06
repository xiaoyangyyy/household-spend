# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
src = r"D:\555\household-spend\_probe\th\t8_20230725173358_14990.rar"
out = r"D:\555\household-spend\_probe\th\t8wk"
subprocess.run([exe, "x", "-y", "-o" + out, src], check=True)
root = Path(out)
for item in sorted((path for path in root.rglob("*.xls") if path.is_file() and path.stem.endswith(("6_WK", "7_WK"))), key=lambda path: path.name):
    sheet = xlrd.open_workbook(item).sheet_by_index(0)
    title = ""
    for index in range(min(4, sheet.nrows)):
        value = " ".join(str(sheet.cell_value(index, 0)).split())
        if value.startswith("ตาราง"):
            title = value
            break
    print(item.name, sheet.ncols, sheet.nrows)
    print(title[:160])
    for index in range(4, 16):
        cells = []
        for col in range(sheet.ncols):
            value = sheet.cell_value(index, col)
            if isinstance(value, float):
                cells.append((col, value))
            elif isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
                cells.append((col, value.strip()[:18]))
        if cells:
            print(index, cells)
