# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tabelle_5_1", "Tabelle_5_2"}:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_19(row)
        if not cells:
            continue
        print(shown, cells[:14])
        shown += 1
        if shown >= 14:
            break
