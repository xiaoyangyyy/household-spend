# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_gem.xml").getroot()
T = mod.T
for table in root.findall(".//table:table", mod.NS):
    name = table.get(T + "name")
    rows = table.findall("table:table-row", mod.NS)
    print("SHEET", name, "rows", len(rows), flush=True)
    shown = 0
    for row in rows:
        cells = mod.row_cells(row)
        if not cells:
            continue
        print(" | ".join(cell[:36] for cell in cells[:12]), flush=True)
        shown += 1
        if shown >= 8:
            break
