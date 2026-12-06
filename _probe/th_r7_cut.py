# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T5.2GB.xls", "T5.3.xls", "T5.4xls.xls"):
    sheet = xlrd.open_workbook(folder / name).sheet_by_index(0)
    hits = []
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith(("ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "ซื้อ", "อาหารและเครื่องดื่ม")):
            hits.append((index, label[:24]))
    print(name, hits[:8])
