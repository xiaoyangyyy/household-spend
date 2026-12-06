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
            self.hrefs.append((text[:160], self._href))
            self._href = None


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.status, response.geturl(), response.read(800000)


def files(url, needles):
    try:
        status, final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        return
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", status, final, flush=True)
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(needle in blob for needle in needles):
            print(" ", text, "=>", href[:240], flush=True)


for url in (
    "https://ine.gob.hn/robots.txt",
    "https://statisticsguyana.gov.gy/robots.txt",
    "https://www.ine.gob.bo/robots.txt",
    "https://stats.gov.dm/robots.txt",
):
    try:
        status, final, body = fetch(url)
        text = body.decode("utf-8", "replace")
        print("ROBOTS", status, final, flush=True)
        print(text[:500], flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)

files(
    "https://ine.gob.hn/encuesta-de-hogares/",
    ("gasto", "consumo", "xlsx", "pdf"),
)
files(
    "https://statisticsguyana.gov.gy/publications/",
    ("household", "budget", "hbs", "hies", "expend", "living condition", "consumption"),
)
