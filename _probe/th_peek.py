# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

import openpyxl

OUT = Path(r"D:\555\household-spend\_probe\th\ye")
OUT.mkdir(exist_ok=True)
zipfile.ZipFile(r"D:\555\household-spend\_probe\th\YE_20250619101248_63224.zip").extractall(OUT)
for path in sorted(OUT.glob("*.xlsx")):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print("===", path.name, book.sheetnames, flush=True)
    sheet = book[book.sheetnames[0]]
    for i, row in enumerate(sheet.iter_rows(max_row=18, values_only=True)):
        cells = [f"{n}:{v}" for n, v in enumerate(row) if v not in (None, "")]
        if cells:
            print(i, " | ".join(str(c)[:70] for c in cells[:8]))
    book.close()
