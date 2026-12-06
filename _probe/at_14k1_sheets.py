# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14k1.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    title = ""
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_expanded(row)
        if cells and any(cell.strip() for cell in cells):
            title = " | ".join(cell for cell in cells if cell.strip())[:140]
            break
    print(name, "|", title, flush=True)
