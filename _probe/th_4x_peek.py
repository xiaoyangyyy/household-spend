# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archives = (
    ("x1", "4X_20230503192622_15846.rar"),
    ("x2", "4X_20230503192801_84055.rar"),
    ("x3", "4X_20230503192856_24972.rar"),
    ("x4", "4X_20230503193030_79469.rar"),
    ("x5", "4X_20230503193221_54206.rar"),
    ("x6", "4X_20230503193415_35171.rar"),
)
for folder, name in archives:
    subprocess.run([exe, "x", "-y", "-o" + str(root / folder), str(root / name)], check=True)
    base = root / folder
    for item in sorted(path for path in base.rglob("*.xls") if path.is_file() and path.stem.lower().replace(" ", "").startswith("table6")):
        sheet = xlrd.open_workbook(item).sheet_by_index(0)
        print("==", folder, item.name, sheet.ncols, flush=True)
        print(" ".join(str(sheet.cell_value(0, 0)).split())[:100], flush=True)
        for index in range(4, 16):
            label = ""
            for col in range(3):
                value = str(sheet.cell_value(index, col)).strip()
                if value:
                    label = value[:18]
                    break
            numbers = [(col, sheet.cell_value(index, col)) for col in range(sheet.ncols) if isinstance(sheet.cell_value(index, col), float)]
            if label.startswith("ค่าใช้จ่ายทั้งสิ้น") and numbers:
                print(numbers, flush=True)
                break
if True:
    sheet = xlrd.open_workbook(next(item for item in (root / "x1").rglob("Table 6_WK62.xls") if item.is_file())).sheet_by_index(0)
    print("food", repr(str(sheet.cell_value(14, 1))[:40]), sheet.cell_value(14, 4), flush=True)
    print("bkkhead", repr(str(sheet.cell_value(7, 7))[:16]), flush=True)
    sheet = xlrd.open_workbook(next(item for item in (root / "x1").rglob("Table 7_WK62.xls") if item.is_file())).sheet_by_index(0)
    for col in (7, 15, 26):
        parts = [str(sheet.cell_value(index, col)).strip() for index in range(4, 12)]
        print(col, " | ".join(part for part in parts if part and not part[:1].isascii())[:60], flush=True)
    for index in range(12, 22):
        label = str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).strip()
        if label.startswith("ค่าใช้จ่ายทั้งสิ้น") or label.startswith("อาหาร และ"):
            print(label[:20], [(col, sheet.cell_value(index, col)) for col in (4, 7, 15)], flush=True)
