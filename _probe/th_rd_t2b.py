# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rD").rglob("T2 WK_47*.xls") if item.is_file())
book = xlrd.open_workbook(path, formatting_info=True)
sheet = book.sheet_by_index(0)
print(book.format_map[book.xf_list[sheet.cell_xf_index(11, 1)].format_key].format_str)
for index in range(sheet.nrows):
    raw = sheet.cell_value(index, 0)
    if not isinstance(raw, str) or not raw.strip():
        continue
    value = sheet.cell_value(index, 1)
    print(index, len(raw) - len(raw.lstrip(" ")), repr(raw.strip()[:70]), value if isinstance(value, float) else "")
