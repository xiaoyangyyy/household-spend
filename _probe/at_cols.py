# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
}
T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
root = ET.parse(r"D:\555\household-spend\_probe\at_main.xml").getroot()


def cells(row):
    out = []
    for cell in row.findall("table:table-cell", NS):
        repeat = int(cell.get(T + "number-columns-repeated") or "1")
        value = cell.get(O + "value")
        if value is None:
            texts = [node.text or "" for node in cell.findall(".//text:p", NS)]
            value = " ".join(texts).strip()
        if repeat > 12 and not value:
            continue
        for _ in range(min(repeat, 3)):
            out.append(value)
    return out


for table in root.findall(".//table:table", NS):
    name = table.get(T + "name")
    if name == "Tabelleninhaltsverzeichnis":
        continue
    rows = table.findall("table:table-row", NS)
    print("===", name, "rows", len(rows))
    for index in (3, 4, 5):
        print(index, cells(rows[index])[:14])
    for row in rows[-3:]:
        got = cells(row)
        if any(got):
            print("tail", " | ".join(got)[:180])
