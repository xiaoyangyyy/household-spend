# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archives = (
    ("ug1", "uG_20230503185048_36501.rar"),
    ("ug2", "uG_20230503185248_97276.rar"),
    ("ug3", "uG_20230503185345_64941.rar"),
    ("ug4", "uG_20230503185456_28694.rar"),
    ("ug5", "uG_20230503185556_60621.rar"),
    ("ug6", "uG_20230503185644_18831.rar"),
)
for folder, name in archives:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)
    base = root / folder
    matches = [path for path in base.rglob("*.xls") if path.is_file() and "6" in path.stem and "16" not in path.stem and "60" not in path.stem]
    for item in matches:
        if not item.stem.lower().replace(" ", "").startswith("table6"):
            continue
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        title = " ".join(str(sheet.cell_value(0, 0)).split())
        print("==", folder, item.name, sheet.ncols)
        print(title[:120])
        for index in range(4, 13):
            cells = []
            for col in range(min(sheet.ncols, 16)):
                value = sheet.cell_value(index, col)
                if isinstance(value, float):
                    cells.append((col, value))
                elif isinstance(value, str) and value.strip():
                    text = value.strip()
                    if not text[:1].isascii() or text[:1].isdigit():
                        cells.append((col, text[:16]))
            if cells and any(isinstance(sheet.cell_value(index, col), float) for col in range(min(sheet.ncols, 8))):
                print(index, cells)
                break
            if cells and index < 8:
                print(index, cells)
