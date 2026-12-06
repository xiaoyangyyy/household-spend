# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import xlrd

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
out = root / "Mp"
for path in sorted(root.glob("Mp_20230503182*.rar")):
    if path.name.endswith("34756.rar"):
        continue
    subprocess.run([exe, "x", "-y", "-o" + str(out), str(path)], check=True)
for item in sorted((path for path in out.rglob("*.xls") if path.is_file()), key=lambda path: path.name):
    if "6_" not in item.stem and "7_" not in item.stem:
        continue
    if item.stem.endswith(("_WK",)):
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
    print(" ", title[:150])
