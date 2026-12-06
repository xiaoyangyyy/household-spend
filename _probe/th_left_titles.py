# -*- coding: utf-8 -*-
from pathlib import Path

import openpyxl

root = Path(r"D:\555\household-spend\_probe\th")
files = list((root / "ye").glob("Table *.xlsx"))
files += [path for path in (root / "y66").rglob("Table *.xlsx") if not path.name.startswith("~$")]
for path in sorted(files, key=lambda item: item.name):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book.active
    title = ""
    for row in sheet.iter_rows(max_row=3, max_col=2, values_only=True):
        for value in row:
            if isinstance(value, str) and value.strip():
                title = " ".join(value.split())
                break
        if title:
            break
    book.close()
    print(path.parent.name, path.name, title[:110], flush=True)
