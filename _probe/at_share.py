# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
root = ET.parse(r"D:\555\household-spend\_probe\at_main.xml").getroot()
for table in root.findall(".//table:table", NS):
    if table.get(T + "name") != "Tab_1b":
        continue
    for row in table.findall("table:table-row", NS)[3:6]:
        for cell in row.findall("table:table-cell", NS):
            texts = ["".join(node.itertext()) for node in cell.findall(".//text:p", NS)]
            if texts:
                print(repr(" ".join(texts))[:40], end=" || ")
        print()
