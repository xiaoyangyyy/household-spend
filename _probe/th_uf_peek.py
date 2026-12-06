# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archives = (
    ("uf1", "uf_20230503183941_82428.rar"),
    ("uf2", "uf_20230503184226_65269.rar"),
    ("uf3", "uf_20230503184415_82935.rar"),
    ("uf4", "uf_20230503184459_55304.rar"),
    ("uf5", "uf_20230503184555_11502.rar"),
)
for folder, name in archives:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)
    base = root / folder
    matches = [path for path in base.rglob("*.xls") if path.is_file() and path.stem.lower().replace(" ", "").startswith("table6")]
    for item in matches:
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        title = " ".join(str(sheet.cell_value(0, 0)).split())
        print("==", folder, item.name, sheet.ncols, sheet.nrows)
        print(title[:150])
        for index in range(3, 14):
            cells = []
            for col in range(min(sheet.ncols, 12)):
                value = sheet.cell_value(index, col)
                if isinstance(value, float):
                    cells.append((col, value))
                elif isinstance(value, str) and value.strip():
                    text = value.strip()
                    if not text[:1].isascii() or text[:1].isdigit():
                        cells.append((col, text[:18]))
            if cells:
                print(index, cells)
