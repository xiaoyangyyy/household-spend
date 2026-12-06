# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    title = ""
    food = ""
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if not cells:
            continue
        if not title:
            title = cells[0][:90]
        if cells[0] in {"01", "00"} and not food:
            food = " | ".join(cells[:8])[:180]
            break
    print(name, "|", title, flush=True)
    if food:
        print(" ", food, flush=True)
