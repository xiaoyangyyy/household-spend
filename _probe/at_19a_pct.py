# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
want = {"Tabelle_2_1a", "Tabelle_2_2a", "Tabelle_2_3a", "Tabelle_2_4a_Teil1", "Tabelle_2_4a_Teil2"}
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in want:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_19(row)
        if not cells:
            continue
        print(shown, " | ".join(cells)[:500])
        shown += 1
        if shown >= 10:
            break
