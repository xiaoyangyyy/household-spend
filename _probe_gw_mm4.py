# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

reader = PdfReader(r"D:\555\household-spend\_probe\gw_condicao.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:6]):
    text = (page.extract_text() or "").replace("\n", " | ")
    print("---", index + 1, text[:400], flush=True)
print("HITS", flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if any(key in low for key in ("despesa", "dépense", "consumo", "alimentação", "alimentacao", "fcfa")):
        print(index + 1, flush=True)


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
    "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read(400000).decode("utf-8", "replace")
    print("SURVEY", response.status, len(html), flush=True)
parser = Links()
parser.feed(html)
for text, href in parser.hrefs:
    blob = (text + " " + href).lower()
    if any(key in blob for key in ("pdf", "xls", "hies", "household", "income", "expend", "survey", "filedown", "download")):
        print(" ", text, "=>", href[:200], flush=True)
