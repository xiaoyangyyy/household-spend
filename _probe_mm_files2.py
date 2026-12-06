# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

reader = PdfReader(r"D:\555\household-spend\_probe\gw_condicao.pdf")
for index in (21, 91, 93, 99):
    text = reader.pages[index].extract_text() or ""
    print("====", index + 1, flush=True)
    for line in text.splitlines():
        if any(key in line.lower() for key in ("despesa", "consumo", "fcfa", "aliment")):
            print(line.strip()[:200], flush=True)

request = urllib.request.Request(
    "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read(400000).decode("utf-8", "replace")
print("HTML", len(html), flush=True)
for needle in ("pdf", "xls", "file", "hies", "download", "onclick"):
    print(needle, html.lower().count(needle), flush=True)
for match in re.findall(r".{40}(?:pdf|HIES|Household).{40}", html, flags=re.I):
    print(match.replace("\n", " ")[:180], flush=True)
