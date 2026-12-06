# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET
from collections import Counter

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14k4.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tabelle_2", "Tabelle_3", "Tabelle_4", "Tabelle_5"}:
        continue
    counts = Counter()
    odd = []
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        nums = [(i, c) for i, c in enumerate(cells) if mod.printed(c)[0] is not None]
        if not nums:
            continue
        counts[len(nums)] += 1
        if len(nums) != 3 and len(odd) < 4:
            odd.append(cells[:8])
    print(name, dict(counts), odd)
