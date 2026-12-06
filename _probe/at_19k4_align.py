# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19k4.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tabelle_1", "Tabelle_2", "Tabelle_3"}:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown in {1, 2, 9, 10, 11} or (shown > 10 and cells[0].strip().startswith("Ernährung")):
            print(shown, list(enumerate(cell.strip() for cell in cells[:12])))
        shown += 1
        if shown > 14:
            break
