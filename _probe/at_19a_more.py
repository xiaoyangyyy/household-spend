# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
want = {"Tabelle_2_1a", "Tabelle_3_1a", "Tabelle_4_3a", "Tabelle_5_1"}
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in want:
        continue
    print("SHEET", name, flush=True)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if not cells:
            continue
        print(len(cells), " | ".join(cells)[:400], flush=True)
        shown += 1
        if shown >= 8:
            break
