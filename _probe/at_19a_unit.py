# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_4_3a":
        continue
    for index, row in enumerate(table.findall("table:table-row", mod.NS)):
        cells = mod.row_cells(row)
        if not cells:
            continue
        blob = " ".join(cells[:4])
        if "in Euro" in blob or "in %" in blob or "in\xa0%" in blob or index in {20, 21, 22, 23, 24}:
            print(index, cells[:6])
