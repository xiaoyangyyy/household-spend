# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T1 WK_47*.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    value = sheet.cell_value(index, 1)
    if not label or isinstance(value, float) or label.startswith(("ตาราง", "TABLE", "ประเภท", "หมายเหตุ")):
        continue
    nxt = ""
    for later in range(index + 1, min(index + 4, sheet.nrows)):
        text = str(sheet.cell_value(later, 0)).replace("\n", " ").strip()
        if text:
            nxt = text[:30]
            break
    print(index, label[:40], "||", nxt)
