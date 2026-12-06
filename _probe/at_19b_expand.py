# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19b.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"B6_1a", "B7_1a"}:
        continue
    print("====", name)
    for row in table.findall("table:table-row", mod.NS):
        blob = "".join(row.itertext())
        if not any(key in blob for key in ("VERBRAUCHSAUSGABEN INSGESAMT", "Weißbrot, Brösel", "Sonstige konservierte oder verarbeitete Fleisch", "Miete für Garage", "Betriebskosten - Eigentumswohnung.")):
            continue
        cells = mod.cells_expanded(row)
        print(cells[:12])
