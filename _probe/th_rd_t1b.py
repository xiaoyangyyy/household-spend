# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T1 WK_47*.xls") if item.is_file())
book = xlrd.open_workbook(path, formatting_info=True)
sheet = book.sheet_by_index(0)
print("format", book.xf_list[sheet.cell_xf_index(13, 1)].format_key, book.format_map[book.xf_list[sheet.cell_xf_index(13, 1)].format_key].format_str)
for index in range(12, 40):
    label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
    value = sheet.cell_value(index, 1)
    if label or isinstance(value, float):
        print(index, repr(label[:40]), value if isinstance(value, float) else "")
