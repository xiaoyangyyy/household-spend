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


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=30) as response:
        return response.read(600000)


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
            self.hrefs.append((" ".join("".join(self._parts).split())[:120], self._href))
            self._href = None


def search(base, query):
    url = base + "?" + urllib.parse.urlencode({"search": query, "per_page": 10, "_fields": "link,title,source_url"})
    try:
        body = get(url)
    except Exception as exc:
        print(type(exc).__name__, query, flush=True)
        return
    print("SEARCH", query, len(body), flush=True)
    try:
        rows = json.loads(body.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        print(body[:200], flush=True)
        return
    for row in rows if isinstance(rows, list) else []:
        title = row.get("title")
        if isinstance(title, dict):
            title = title.get("rendered", "")
        print(" ", title, "=>", row.get("source_url") or row.get("link"), flush=True)


body = get("https://stats.gov.dm/survey/list-of-surveys/2018-survey-of-living-conditions-household-budget-survey-commences/")
parser = Links()
parser.feed(body.decode("utf-8", "replace"))
print("DOMINICA links", len(parser.hrefs), flush=True)
for text, href in parser.hrefs:
    blob = (text + " " + href).lower()
    if any(key in blob for key in ("pdf", "xls", "budget", "living", "expend", "household", "report")):
        print(" ", text, "=>", href[:200], flush=True)

search("https://www.ine.gob.bo/wp-json/wp/v2/media", "presupuesto familiar")
search("https://www.ine.gob.bo/wp-json/wp/v2/media", "condiciones de vida")
search("https://www.ine.gob.bo/wp-json/wp/v2/posts", "gasto de consumo")
search("https://stats.gov.dm/wp-json/wp/v2/media", "household budget")
