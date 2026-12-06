# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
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
            self.hrefs.append((" ".join("".join(self._parts).split())[:160], self._href))
            self._href = None


def show(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            body = response.read(700000)
            print("PAGE", response.status, response.geturl(), len(body), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        return
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("links", len(parser.hrefs), flush=True)
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in (".pdf", ".xls", ".xlsx", "download", "إنفاق", "انفاق", "expenditure", "household", "budget")):
            print(" ", text, "=>", href[:220], flush=True)


show("https://www.csb.gov.kw/robots.txt")
show("https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1")
show("https://www.csb.gov.kw/Pages/Studies.aspx?ID=53&ParentCatID=5")
show("https://ihsi.gouv.ht/statistiques/enquetes_nationales/enquete_de_structure")
