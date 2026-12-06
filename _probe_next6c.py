# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.ine.gob.bo/index.php/estadisticas-sociales/empleo-mercado-laboral/encuesta-de-hogares/",
    "https://statisticsguyana.gov.gy/surveys/",
    "https://statisticsguyana.gov.gy/publications/",
    "https://ine.gob.hn/encuesta-de-hogares/",
    "https://stats.gov.dm/publications/reports/",
]
KEYS = (
    "gasto", "consumo", "presupuesto", "hogar", "familia", "enigh",
    "despesa", "household", "expend", "hies", "hbs", "budget", "living",
    "survey", "income", "ingreso", "pdf", "pobreza", "condicion",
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
            self.hrefs.append((text[:100], self._href))
            self._href = None


for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=25) as response:
            body = response.read(500000)
            final = response.geturl()
            status = response.status
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", status, len(body), final, "links", len(parser.hrefs), flush=True)
    shown = 0
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in KEYS):
            print(" ", text, "=>", href[:200], flush=True)
            shown += 1
            if shown >= 25:
                break
