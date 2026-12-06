# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T3.3GB.xls", "T3.4WK.xls", "T3.5WK.xls"):
    sheet = xlrd.open_workbook(next(folder.rglob(name))).sheet_by_index(0)
    print("====", name)
    print(repr(str(sheet.cell_value(1, 0))[:220]))
    for col in range(1, 12):
        parts = []
        for index in range(4, 10):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value and value not in parts:
                parts.append(value)
        print(col, " | ".join(parts)[:120])
    print("--- data ---")
    shown = 0
    for index in range(10, sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if not label:
            continue
        values = []
        for col in range(1, 12):
            raw = sheet.cell_value(index, col)
            if isinstance(raw, float):
                values.append(f"{col}:{raw}")
        if values or label.startswith(("หมายเหตุ", "ที่มา", "ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ซื้อ")):
            print(index, label[:36], " ".join(values[:6]))
            shown += 1
        if shown >= 8:
            break
