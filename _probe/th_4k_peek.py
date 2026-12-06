# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archives = (
    ("k1", "4K_20230503190844_80518.rar"),
    ("k2", "4K_20230503191141_33544.rar"),
    ("k3", "4K_20230503192807_36281.rar"),
    ("k4", "4K_20230503192859_65232.rar"),
    ("k5", "4K_20230503193206_81502.rar"),
    ("k6", "4K_20230503193312_43628.rar"),
)
for folder, name in archives:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)
    base = root / folder
    for item in sorted(path for path in base.rglob("*.xls") if path.is_file()):
        if not item.stem.lower().replace(" ", "").startswith("table6"):
            continue
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        print("==", folder, item.name, sheet.ncols, flush=True)
        print(" ".join(str(sheet.cell_value(0, 0)).split())[:110], flush=True)
        for index in range(4, 16):
            numbers = [(col, sheet.cell_value(index, col)) for col in range(min(sheet.ncols, 22)) if isinstance(sheet.cell_value(index, col), float)]
            label = ""
            for col in range(3):
                value = str(sheet.cell_value(index, col)).strip()
                if value:
                    label = value[:20]
                    break
            if numbers and label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
                print(index, label, numbers, flush=True)
                break
            if index < 8 and label:
                heads = [(col, str(sheet.cell_value(index, col)).strip()[:14]) for col in range(min(sheet.ncols, 16)) if str(sheet.cell_value(index, col)).strip() and not str(sheet.cell_value(index, col)).strip()[:1].isascii()]
                if heads:
                    print(index, heads, flush=True)
