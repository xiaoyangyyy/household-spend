# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_age.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tab_1a", "Tab_2a", "Tab_3a"}:
        continue
    print("SHEET", name, flush=True)
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if not cells:
            continue
        if cells[0] in {"< 30 Jahre", "00"} or cells[0].startswith("in Euro") or "Jahre" in cells[0] or cells[0].startswith("Alter"):
            print(len(cells), " | ".join(cells), flush=True)
