# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14more.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name == "B_01_2":
        for row in table.findall("table:table-row", mod.NS):
            cells = mod.cells_expanded(row)
            if cells and cells[0].startswith("ERN"):
                print("equiv", cells[6:11])
                break
    if name == "Tab_3":
        for row in table.findall("table:table-row", mod.NS):
            cells = mod.cells_office(row)
            if cells and cells[0].startswith("Ernährung, Alkohol"):
                print("food", cells)
                break
        markers = []
        for row in table.findall("table:table-row", mod.NS):
            cells = mod.cells_office(row)
            blob = " ".join(cells[:4])
            if "Äquivalenz" in blob or blob.strip().endswith("in Euro") or "in %" in blob[:40]:
                markers.append(blob[:80])
        print("markers", markers[:8])
