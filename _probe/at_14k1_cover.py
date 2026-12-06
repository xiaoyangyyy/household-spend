# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
root = ET.parse(r"D:\555\household-spend\_probe\at_14k1.xml").getroot()
ns = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
for table in root.findall(".//table:table", ns):
    if table.get(T + "name") not in {"Tabelle_2", "Tabelle_11"}:
        continue
    print("====", table.get(T + "name"))
    shown = 0
    for row in table.findall("table:table-row", ns):
        if not "".join(row.itertext()).strip():
            continue
        if shown not in {1, 2, 3}:
            shown += 1
            continue
        parts = []
        for child in list(row):
            tag = child.tag.split("}")[-1]
            text = "".join(child.itertext()).strip().replace("\xa0", " ")[:28]
            repeat = child.get(T + "number-columns-repeated") or "1"
            span = child.get(T + "number-columns-spanned") or "1"
            parts.append(f"{tag[0]} r{repeat}/s{span}:{text}")
        print(shown, " | ".join(parts)[:300])
        shown += 1
        if shown > 3:
            break
