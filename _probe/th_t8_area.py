# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
pairs = (
    ("t8c", "t8_20230503183249_65976.rar"),
    ("t8s", "t8_20230503183619_64839.rar"),
    ("t8gb", "t8_20230725173509_82608.rar"),
)
for folder, name in pairs:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)
for folder in ("t8c", "t8s", "t8gb"):
    base = root / folder
    for item in sorted(path for path in base.rglob("*.xls") if path.is_file() and (path.stem.startswith("ตาราง 6") or path.stem.startswith("ตาราง 7"))):
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        title = " ".join(str(sheet.cell_value(0, 0)).split())
        print("==", folder, item.name, sheet.ncols, sheet.nrows)
        print(title[:140])
        for index in range(4, 16):
            cells = []
            for col in range(sheet.ncols):
                value = sheet.cell_value(index, col)
                if isinstance(value, float):
                    cells.append((col, value))
                elif isinstance(value, str) and value.strip() and not value.strip()[:1].isascii():
                    cells.append((col, value.strip()[:16]))
            if cells:
                print(index, cells)
                if index > 11 and isinstance(sheet.cell_value(index, 4), float):
                    break
