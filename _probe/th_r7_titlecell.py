# -*- coding: utf-8 -*-
import json
from pathlib import Path

import xlrd

for line in Path(r"D:\555\household-spend\th_ses.jsonl").open(encoding="utf-8"):
    row = json.loads(line)
    if row["id"].startswith("TH-SES-2554-N7-"):
        print("N7", repr(row["statistic"][:120]))
        break

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
for name in ("T3.1WK.xls", "T3.2WK.xls", "T5.1WK.xls", "T1WK.xls"):
    sheet = xlrd.open_workbook(next(folder.rglob(name))).sheet_by_index(0)
    print("==", name)
    for index in range(3):
        for col in range(min(sheet.ncols, 3)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value:
                print(index, col, repr(value[:90]))
