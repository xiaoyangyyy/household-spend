# -*- coding: utf-8 -*-
import re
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
            self.hrefs.append((" ".join("".join(self._parts).split())[:140], self._href))
            self._href = None


for url in (
    "https://www.csostat.gov.mm/Home/HouseholdSH",
    "https://www.csostat.gov.mm/Home/HouseholdMyan",
):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=40) as response:
            html = response.read(800000).decode("utf-8", "replace")
            print("PAGE", response.status, response.geturl(), len(html), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(html)
    print("links", len(parser.hrefs), flush=True)
    for text, href in parser.hrefs:
        blob = (text + " " + href).lower()
        if any(key in blob for key in ("pdf", "xls", "expend", "income", "household", "hies", "survey", "download", "file")):
            print(" ", text, "=>", href[:200], flush=True)
    text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
    print("text lines", len(lines), flush=True)
    for line in lines:
        if any(key in line.lower() for key in ("expend", "income", "household", "survey", "kyat", "food")):
            print(" ", line[:180], flush=True)
