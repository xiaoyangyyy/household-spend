# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14more.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tab_3":
        continue
    shown = 0
    capture = False
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not cells:
            continue
        if "Äquivalenzausgaben insgesamt" in cells[0] or (capture and shown < 6):
            print(cells[:8])
            capture = True
            shown += 1
            if shown >= 4:
                break
