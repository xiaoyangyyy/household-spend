# -*- coding: utf-8 -*-
import ssl
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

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
            self.hrefs.append((" ".join("".join(self._parts).split())[:140], self._href))
            self._href = None


request = urllib.request.Request(
    "https://www.csostat.gov.mm/PublicationAndRelease/StatisticalYearbook",
    headers={"User-Agent": "Mozilla/5.0"},
)
try:
    with OPENER.open(request, timeout=40) as response:
        html = response.read(800000).decode("utf-8", "replace")
        print("YB", response.status, len(html), flush=True)
except Exception as exc:
    print(type(exc).__name__, "yearbook", flush=True)
    html = ""
if html:
    parser = Links()
    parser.feed(html)
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in ("pdf", "year", "household", "expend", "income", "chapter", "download")):
            print(" ", text, "=>", href[:200], flush=True)

path = urllib.parse.quote(
    "/Menu_principal/Pubicações/ILAP/perfil_pbreza_2010.pdf",
    safe="/",
)
url = "https://www.stat-guinebissau.com" + path
dest = Path(r"D:\555\household-spend\_probe\gw_ilap2010.pdf")
print("ILAP", url, flush=True)
try:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=90) as response:
        data = response.read()
        print("status", response.status, response.headers.get("Content-Type"), len(data), data[:5], flush=True)
        if data[:4] == b"%PDF":
            dest.write_bytes(data)
except Exception as exc:
    print(type(exc).__name__, "ilap", flush=True)

if dest.exists() and dest.stat().st_size > 1000:
    reader = PdfReader(str(dest))
    print("pages", len(reader.pages), flush=True)
    for index, page in enumerate(reader.pages[:8]):
        text = page.extract_text() or ""
        print("---", index + 1, len(text), flush=True)
        print(text[:600].replace("\n", " | "), flush=True)
