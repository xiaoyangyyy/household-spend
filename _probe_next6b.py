# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.ine.gob.bo/",
    "https://statistics.gov.sb/",
    "https://ine.cv/",
    "https://statisticsguyana.gov.gy/",
    "https://www.ine.gob.hn/",
    "https://stats.gov.dm/survey/list-of-surveys/",
]
KEYS = (
    "gasto", "consumo", "presupuesto", "hogar", "familia", "enigh", "encuesta",
    "despesa", "agregado", "orcamento", "orçamento", "household", "expend",
    "hies", "hbs", "budget", "living", "survey", "publication", "publica",
    "informe", "relatorio", "relatório",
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
            text = " ".join("".join(self._parts).split())
            self.hrefs.append((text[:80], self._href))
            self._href = None


for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=20) as response:
            body = response.read(400000)
            final = response.geturl()
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", final, "links", len(parser.hrefs), flush=True)
    shown = 0
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in KEYS):
            print(" ", text, "=>", href[:160], flush=True)
            shown += 1
            if shown >= 15:
                break
    if shown == 0:
        for text, href in parser.hrefs[:8]:
            print(" sample", text, "=>", href[:140], flush=True)
