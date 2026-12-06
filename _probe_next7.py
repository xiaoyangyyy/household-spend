# -*- coding: utf-8 -*-
import json
import ssl
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://statistics-suriname.org/",
    "https://ihsi.gouv.ht/",
    "https://www.insbu.bi/",
    "https://www.onei.gob.cu/",
    "https://www.ine.st/",
    "https://www.inseed.km/",
]
KEYS = (
    "expend", "hies", "hbs", "budget", "consum", "gasto", "consumo", "menage",
    "ménage", "household", "dépense", "depense", "despesa", "living", "orcamento",
    "presupuesto", "enquête", "enquete",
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
            body = response.read(300000)
            final = response.geturl()
            status = response.status
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print(status, len(body), final, "links", len(parser.hrefs), flush=True)
    shown = 0
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in KEYS):
            print(" ", text, "=>", href[:180], flush=True)
            shown += 1
            if shown >= 8:
                break

url = "https://ine.gob.hn/wp-json/wp/v2/media?" + urllib.parse.urlencode(
    {"search": "gasto", "per_page": 10, "_fields": "source_url,title"}
)
try:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        body = response.read(200000)
    print("HN", response.status if False else 200, len(body), flush=True)
    rows = json.loads(body.decode("utf-8", "replace"))
    for row in rows if isinstance(rows, list) else []:
        title = row.get("title")
        if isinstance(title, dict):
            title = title.get("rendered", "")
        print(" ", title, "=>", row.get("source_url"), flush=True)
except Exception as exc:
    print(type(exc).__name__, "hn-media", flush=True)
