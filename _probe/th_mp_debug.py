# -*- coding: utf-8 -*-
import importlib.util

import xlrd

spec = importlib.util.spec_from_file_location("write_th", r"D:\555\household-spend\_write_th.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
path = next(item for item in module.ROOT.joinpath("_probe", "th", "Mp").rglob("ตาราง 6_WK.xls") if item.is_file())
sheet = xlrd.open_workbook(path).sheet_by_index(0)
rows = module.parse_xls(sheet, module.T52, "R6", "2552", module.URL52)
print("n", len(rows))
for row in rows:
    if row["category"].startswith("ค่าใช้จ่าย") and row["value"] == 16205:
        print(row["geo"], row["category"][:40], row["id"])
print("geos", sorted({row["geo"] for row in rows})[:12])
