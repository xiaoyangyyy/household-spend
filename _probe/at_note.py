# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
root = ET.parse(r"D:\555\household-spend\_probe\at_main.xml").getroot()
for table in root.findall(".//table:table", NS):
    name = table.get("{urn:oasis:names:tc:opendocument:xmlns:table:1.0}name")
    if name != "Tab_1b":
        continue
    texts = []
    for node in table.findall(".//text:p", NS):
        if node.text and node.text.startswith("Q:"):
            texts.append("".join(node.itertext()))
    print(texts[-1] if texts else "none")
