# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
path = r"D:\555\household-spend\_probe\th\Mp_20230503182041_34756.rar"
out = r"D:\555\household-spend\_probe\th\Mp"
subprocess.run([exe, "x", "-y", "-o" + out, path], check=True)
root = Path(out)
for item in sorted((path for path in root.rglob("*.xls") if path.is_file()), key=lambda path: path.name):
    if not item.stem.endswith(("6_WK", "7_WK")):
        continue
    sheet = xlrd.open_workbook(item).sheet_by_index(0)
    title = ""
    for index in range(min(4, sheet.nrows)):
        for col in range(min(3, sheet.ncols)):
            value = " ".join(str(sheet.cell_value(index, col)).split())
            if value.startswith("ตาราง"):
                title = value
                break
        if title:
            break
    print(item.name, sheet.ncols, sheet.nrows)
    print(title[:140])
    print("cell76", repr(str(sheet.cell_value(7, 6))[:30]))
    print("total", sheet.cell_value(11, 4), sheet.cell_value(15, 4) if sheet.nrows > 15 else "")
