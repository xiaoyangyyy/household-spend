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
            self.hrefs.append((" ".join("".join(self._parts).split())[:110], self._href))
            self._href = None


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.geturl(), response.read(800000)


def show(url, needles=None, samples=12):
    try:
        final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        return
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", final, "links", len(parser.hrefs), flush=True)
    if needles:
        shown = 0
        for text, href in parser.hrefs:
            blob = (text + " " + href).lower()
            if any(needle in blob for needle in needles):
                print(" ", text, "=>", href[:200], flush=True)
                shown += 1
        if shown:
            return
    for text, href in parser.hrefs[:samples]:
        if text or href:
            print(" sample", text, "=>", href[:160], flush=True)


show(
    "https://statistics-suriname.org/",
    ("budget", "huishoud", "bested", "enquete", "enquête", "household", "inkomen", "consumptie", "hbs", "survey"),
)
show("https://ihsi.gouv.ht/", None, 20)
show("https://www.ine.st/", None, 20)
