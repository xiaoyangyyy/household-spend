# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_99.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name != "Tabelle_2":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown in {1, 5} or any(cell.startswith("Äquivalenz") or "Wien" in cell for cell in cells[:2]):
            print(shown, [cell.strip() for cell in cells if cell.strip()][:16])
        shown += 1
print("shown", shown)
text = Path(r"D:\555\household-spend\_probe\at_99.xml").read_text(encoding="utf-8")
index = text.find("Euro*")
print(text[max(0, index - 80):index + 400].replace("><", ">\n<")[:700])
