# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_09.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_8":
        continue
    for row in table.findall("table:table-row", mod.NS):
        if "".join(row.itertext()).startswith("Alkoholfreie Getränke"):
            cells = mod.cells_office(row)
            print([repr(cell) for cell in cells[:10]])
            break
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if cells and "Dezil" in "".join(cells):
            pass
print("decile header")
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_11":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown == 1:
            print([repr(cell) for cell in cells if cell.strip()][:4])
            print("ncols", len([cell for cell in cells if cell.strip()]))
        shown += 1
        if shown > 3:
            break
