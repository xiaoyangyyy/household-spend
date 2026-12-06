# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self._href = None
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href = dict(attrs).get("href") or ""
            self._parts = []

    def handle_data(self, data):
        if self._href is not None:
            self._parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.hrefs.append((" ".join("".join(self._parts).split())[:100], self._href))
            self._href = None


request = urllib.request.Request(
    "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=009",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=25) as response:
    html = response.read(200000).decode("utf-8", "replace")
parser = Links()
parser.feed(html)
print("MMSIS", len(parser.hrefs), flush=True)
for text, href in parser.hrefs:
    print(" ", text, "=>", href[:180], flush=True)

url = "https://www.stat-guinebissau.com/Menu_principal/IV_RGPH/rgph1/condicao_vida_agregado.pdf"
dest = Path(r"D:\555\household-spend\_probe\gw_condicao.pdf")
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=90) as response:
    data = response.read()
    print("PDF", response.status, len(data), flush=True)
    dest.write_bytes(data)
