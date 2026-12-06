# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_ew.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tab_2a", "Tab_3a"}:
        continue
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if cells and cells[0].startswith("Q:"):
            print(name, cells[0][:700])
            print("---")
