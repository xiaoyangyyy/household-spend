# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_pct.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tab_1a", "Tab_1b"}:
        continue
    print("SHEET", name)
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if cells and not cells[0].startswith("Q:"):
            print(cells[0][:70], "|", cells[-1][:20] if len(cells) > 1 else "")
