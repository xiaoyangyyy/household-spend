# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14k1.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name != "Tabelle_2":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_expanded(row)
        if not any(cell.strip() for cell in cells):
            continue
        head = cells[0].strip()
        if shown < 14 or not head or "in %" in " ".join(cells[:3]) or head.startswith("Anzahl") or "Mittel" in head or "Median" in head or head.startswith("Verbrauchs"):
            print(shown, cells[:6])
        shown += 1
    print("rows", shown)
