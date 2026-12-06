# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th")
folders = ("ug2", "ug3", "ug4", "ug5", "ug6", "k2", "k3", "k4", "k5", "k6")
for folder in folders:
    matches = [path for path in (root / folder).rglob("*.xls") if path.is_file() and "7" in path.stem.lower().replace(" ", "") and "17" not in path.stem.lower().replace(" ", "")]
    print("====", folder, [path.name for path in matches], flush=True)
    if not matches:
        continue
    sheet = xlrd.open_workbook(matches[0]).sheet_by_index(0)
    print(" ".join(str(sheet.cell_value(0, 0)).split())[:90], "ncols", sheet.ncols, flush=True)
    for index in range(4, 12):
        cells = []
        for col in range(sheet.ncols):
            value = " ".join(str(sheet.cell_value(index, col)).split())
            if value and not value[:1].isascii():
                cells.append(f"{col}:{value[:22]}")
        if cells:
            print(index, " ".join(cells)[:220], flush=True)
    for index in range(10, 24):
        label = ""
        for col in range(3):
            value = str(sheet.cell_value(index, col)).strip()
            if value:
                label = value
                break
        if label.startswith("ค่าใช้จ่ายทั้งสิ้น"):
            numbers = [(col, sheet.cell_value(index, col)) for col in range(sheet.ncols) if isinstance(sheet.cell_value(index, col), float)]
            print(numbers[:12], flush=True)
            break
