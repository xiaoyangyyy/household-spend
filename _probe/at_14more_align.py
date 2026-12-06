# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET
from collections import Counter

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14more.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name in {"B_01_1", "B_01_2"}:
        counts = Counter()
        odd = []
        for row in table.findall("table:table-row", mod.NS):
            cells = mod.cells_expanded(row)
            first = next((i for i, cell in enumerate(cells) if mod.printed(cell)[0] is not None), None)
            if first is None:
                continue
            counts[first] += 1
            if first != 6 and len(odd) < 3:
                odd.append(cells[:12])
        print(name, dict(counts))
        for item in odd:
            print(" ", item)
    if name == "Tab_3":
        print("==== states")
        shown = 0
        for row in table.findall("table:table-row", mod.NS):
            cells = mod.cells_office(row)
            if not any(cell.strip() for cell in cells):
                continue
            print(shown, cells)
            shown += 1
            if shown >= 5:
                break
