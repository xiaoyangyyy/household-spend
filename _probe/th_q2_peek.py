# -*- coding: utf-8 -*-
import subprocess
from pathlib import Path

import openpyxl

exe = r"C:\Program Files\NVIDIA Corporation\NVIDIA App\7z.exe"
root = Path(r"D:\555\household-spend\_probe\th")
archive = root / "Q2_20241111150556_23639.rar"
out = root / "q2b"
subprocess.run([exe, "x", "-y", "-o" + str(out), str(archive)], check=True)
for path in sorted(out.rglob("*")):
    if not path.is_file():
        continue
    stem = path.stem.lower().replace(" ", "")
    if not any(token in stem for token in ("6_66", "7_66")):
        continue
    if path.name.startswith("~$"):
        continue
    print("==", path.name, flush=True)
    book = openpyxl.load_workbook(path, data_only=True)
    sheet = book.active
    print(str(sheet.cell(1, 1).value or "")[:140], flush=True)
    print("ncols", sheet.max_column, "nrows", sheet.max_row, flush=True)
    for row in sheet.iter_rows(max_row=16, max_col=8, values_only=True):
        cells = [str(value).replace("\n", " ")[:24] for value in row if value not in (None, "")]
        if cells:
            print(" | ".join(cells)[:160], flush=True)
    book.close()
