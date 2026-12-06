# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
AR = ("إنفاق", "اسرة", "أسرة", "ميزانية", "مسح", "استهلاك", "معيشة", "دخل")
LATIN = ("enquet", "enquête", "ecvm", "ecvh", "budget", "depense", "dépense", "menage", "ménage", "condition", "pdf", "household", "expenditure", "survey")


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


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.geturl(), response.read(500000)


def show(url, needles, samples=0):
    try:
        final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        return
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    print("PAGE", final, "links", len(parser.hrefs), flush=True)
    shown = 0
    for text, href in parser.hrefs:
        blob = text + " " + href
        if any(needle in blob or needle in blob.lower() for needle in needles):
            print(" ", text, "=>", href[:200], flush=True)
            shown += 1
            if shown >= 20:
                break
    if shown == 0 and samples:
        for text, href in parser.hrefs[:samples]:
            print(" sample", text, "=>", href[:160], flush=True)


show("https://ihsi.gouv.ht/statistiques/enquetes_nationales", LATIN, 15)
show("https://www.csb.gov.kw/", AR + ("household", "expenditure", "budget", "income", "survey", "احص"), 8)
show("https://www.data.gov.bh/pages/homepage/", AR + ("household", "expenditure", "budget", "survey"), 8)
