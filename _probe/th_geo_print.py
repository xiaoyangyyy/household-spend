# -*- coding: utf-8 -*-
import sys
from pathlib import Path

import xlrd

sys.path.insert(0, r"D:\555\household-spend")
import _write_th

root = Path(r"D:\555\household-spend\_probe\th")
sheet = xlrd.open_workbook(next(path for path in (root / "ug2").rglob("Table 7_GB.xls") if path.is_file())).sheet_by_index(0)
for col, name in _write_th.occupation_geos(sheet, "กทม. และ 3 จังหวัด"):
    print(col, name)
