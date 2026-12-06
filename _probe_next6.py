# -*- coding: utf-8 -*-
import re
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
KEYS = ("expend", "hies", "hbs", "budget", "consum", "living", "gasto", "consumo", "despesa", "household", "ingreso", "enigh", "presupuesto", "orcamento", "orçamento")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href") or ""
        if href:
            self.hrefs.append(href)


for url in URLS:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=20) as response:
            body = response.read(400000)
            final = response.geturl()
            status = response.status
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    text = body.decode("utf-8", "replace")
    parser = Links()
    parser.feed(text)
    hits = []
    for href in parser.hrefs:
        low = href.lower()
        if any(key in low for key in KEYS):
            hits.append(href)
    print(status, len(body), final, "hits", len(hits), flush=True)
    for href in hits[:12]:
        print(" ", href[:180], flush=True)
