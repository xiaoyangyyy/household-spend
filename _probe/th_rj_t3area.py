# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rj")
for name in ("T3.3WK-45*.xls", "T3.4WK-45*.xls", "T3.5WK-45*.xls"):
    path = next(item for item in root.rglob(name) if item.is_file())
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("====", path.name, sheet.ncols, sheet.nrows)
    print(repr(str(sheet.cell_value(0, 0))[:140]))
    for col in range(1, 12):
        parts = []
        for index in range(3, 12):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value and value not in parts and not value[:1].isascii():
                parts.append(value)
        if parts:
            print(col, " | ".join(parts)[:90])
    for index in range(12, 22):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if not label:
            continue
        values = []
        for col in (1, 2, 5):
            raw = sheet.cell_value(index, col)
            if isinstance(raw, float):
                values.append(f"{col}:{raw}")
        print(index, label[:28], " ".join(values))
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            print("cut", index)
            break
