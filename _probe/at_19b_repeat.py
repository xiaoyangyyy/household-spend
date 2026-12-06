# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19b.xml").getroot()
needles = ("Fleischprodukte", "Miete für Garage", "Betriebskosten - Eigentumswohnung", "Weißbrot")
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"B6_1a", "B7_1a"}:
        continue
    for row in table.findall("table:table-row", mod.NS):
        blob = "".join(row.itertext())
        if not any(needle in blob for needle in needles):
            continue
        print("====", name, blob[:70])
        for cell in row.findall("table:table-cell", mod.NS):
            text = "".join(cell.itertext()).strip()[:50]
            repeat = cell.get(mod.T + "number-columns-repeated") or "1"
            span = cell.get(mod.T + "number-columns-spanned") or "1"
            print(f"  rep={repeat} span={span} {text!r}")
        print()
