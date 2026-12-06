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

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href") or ""
            if href:
                self.hrefs.append(href)


for url in (
    "https://www.ine.st/index.php/informacoes-estatisticas/inqueritos/iof",
    "https://ihsi.gouv.ht/publications/publications_ponctuelles",
):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with OPENER.open(request, timeout=25) as response:
            body = response.read(500000)
            print("PAGE", response.status, response.geturl(), len(body), flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    parser = Links()
    parser.feed(body.decode("utf-8", "replace"))
    seen = []
    for href in parser.hrefs:
        low = href.lower()
        if any(key in low for key in (".pdf", ".xls", "upload", "document", "fichier", "budget", "depens", "consomm", "ecv", "iof", "menage")):
            if href not in seen:
                seen.append(href)
    print("hits", len(seen), flush=True)
    for href in seen[:25]:
        print(" ", href[:200], flush=True)
