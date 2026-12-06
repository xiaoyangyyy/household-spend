# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
}
T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"


def cells(row):
    out = []
    for cell in row.findall("table:table-cell", NS):
        repeat = int(cell.get(T + "number-columns-repeated") or "1")
        texts = ["".join(node.itertext()) for node in cell.findall(".//text:p", NS)]
        value = " ".join(part.strip() for part in texts if part.strip())
        if not value:
            value = cell.get(O + "value") or ""
        if repeat > 15 and not value:
            continue
        for _ in range(min(repeat, 2)):
            out.append(value)
    return out


for path in (r"D:\555\household-spend\_probe\at_land.xml", r"D:\555\household-spend\_probe\at_size.xml"):
    root = ET.parse(path).getroot()
    print("FILE", path)
    for table in root.findall(".//table:table", NS):
        name = table.get(T + "name")
        rows = table.findall("table:table-row", NS)
        print("---", name, len(rows))
        shown = 0
        for row in rows:
            got = cells(row)
            if any(got):
                print(shown, " | ".join(got[:12])[:240])
                shown += 1
                if shown >= 8:
                    break
