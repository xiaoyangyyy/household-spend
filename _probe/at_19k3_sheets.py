# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19k3.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name and not name.startswith("Tabelle_"):
        print("skip", name[:40])
        continue
    title = ""
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        title = next((cell.strip() for cell in cells if cell.strip()), "")
        if title:
            break
    print(name, "|", title[:120])
