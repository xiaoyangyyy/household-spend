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
            self.hrefs.append((" ".join("".join(self._parts).split())[:160], self._href))
            self._href = None


for url in (
    "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=009",
    "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004",
):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            body = response.read(400000).decode("utf-8", "replace")
            print("PAGE", response.status, response.geturl(), len(body), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body)
    print("links", len(parser.hrefs), flush=True)
    for text, href in parser.hrefs:
        print(" ", text, "=>", href[:200], flush=True)
