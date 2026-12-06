# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T3.1WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    if label.startswith(("อัตราร้อยละ", "ขนาดของครัวเรือน", "ค่าใช้จ่ายเกี่ยวกับการอุปโภค", "1/")):
        print(index, label[:40])
