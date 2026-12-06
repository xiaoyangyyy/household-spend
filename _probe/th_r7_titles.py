# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for path in sorted(folder.glob("*.xls")):
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_index(0)
    title = ""
    for index in range(min(3, sheet.nrows)):
        for col in range(min(3, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                title = value
                break
        if title:
            break
    print(path.name, "|", title[:110])
