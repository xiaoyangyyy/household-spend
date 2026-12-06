# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
}
root = ET.parse(r"D:\555\household-spend\_probe\at_main.xml").getroot()
tables = root.findall(".//table:table", NS)
print("tables", len(tables))
for table in tables:
    print("NAME", table.get("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}name"))
    shown = 0
    for row in table.findall("table:table-row", NS):
        cells = []
        for cell in row.findall("table:table-cell", NS):
            repeat = int(cell.get("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}number-columns-repeated") or "1")
            texts = [node.text or "" for node in cell.findall(".//text:p", NS)]
            value = cell.get("{urn:oasis:names:tc:opendocument:xmlns:office:1.0}value")
            shown_value = value if value is not None else " ".join(texts).strip()
            if repeat > 20 and not shown_value:
                continue
            for _ in range(min(repeat, 8)):
                cells.append(shown_value)
        if any(cells):
            print(shown, " | ".join(cells[:8])[:220])
            shown += 1
            if shown >= 25:
                break
