# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_99.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_2":
        continue
    for index, row in enumerate(table.findall("table:table-row", mod.NS)):
        cells = mod.cells_office(row)
        if cells and "quivalenz" in "".join(cells):
            print(index, repr(cells[0]), repr(cells[1] if len(cells) > 1 else ""))
