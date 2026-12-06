# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_09.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_3":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown in {1, 2} or (cells[0].startswith("Ernährung") or "in %" in " ".join(cells[:3]) or cells[0].startswith("Haushaltsausgaben")):
            print(shown, cells)
        shown += 1
        if shown > 16:
            break
