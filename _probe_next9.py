# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://cosit.gov.iq/",
    "https://www.amar.org.ir/",
    "https://www.csostat.gov.mm/",
    "https://www.ine.gov.ve/",
    "https://www.stat-guinebissau.com/",
    "https://www.inseed.td/",
]
KEYS = (
    "expend", "hies", "hbs", "budget", "consum", "gasto", "depense", "dépense",
    "menage", "household", "income", "إنفاق", "اسرة", "أسرة", "مصرف", "خانوار",
    "هزینه", "enquête", "enquete", "orcamento", "despesa", "survey", "pdf",
)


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


for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=18) as response:
            body = response.read(250000)
            print(response.status, len(body), response.geturl(), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    shown = 0
    for text, href in parser.hrefs:
        blob = text + " " + href
        if any(key in blob or key in blob.lower() for key in KEYS):
            print(" ", text, "=>", href[:170], flush=True)
            shown += 1
            if shown >= 8:
                break
    if shown == 0:
        print(" links", len(parser.hrefs), flush=True)
