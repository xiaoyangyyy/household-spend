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
            text = " ".join("".join(self._parts).split())
            self.hrefs.append((text[:140], self._href))
            self._href = None


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.geturl(), response.read(700000)


def show(url, needles):
    try:
        final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        return
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", final, flush=True)
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(needle in blob for needle in needles):
            print(" ", text, "=>", href[:220], flush=True)


show("https://statisticsguyana.gov.gy/surveys/", ("hbs", "budget", "living condition", "household income", "expenditure"))
show(
    "https://www.ine.gob.bo/index.php/estadisticas-sociales/empleo-mercado-laboral/encuesta-de-hogares/",
    ("gasto", "consumo", "presupuesto"),
)
show("https://ine.gob.hn/2024/11/13/encuesta-permanente-de-hogares-de-propositos-multiples-ephpm-2024/", ("gasto", "consumo", "pdf", "ingreso"))
