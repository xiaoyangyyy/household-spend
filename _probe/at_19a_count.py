# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tabelle_1_1", "Tabelle_4_3a", "Tabelle_4_1a"}:
        continue
    n = 0
    data = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if not cells:
            continue
        n += 1
        if cells[0] in {"Haushaltsausgaben insgesamt", "Ernährung, alkoholfreie Getränke"} or n <= 4:
            print(name, n, cells[:12])
        if len(cells) > 2 and mod.printed(cells[2])[0] is not None and not cells[0].startswith("Anzahl") and "Haushaltsgröße" not in cells[0]:
            data += 1
    print(name, "rows", n, "data", data)
