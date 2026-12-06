# -*- coding: utf-8 -*-
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


class Inputs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.fields = []

    def handle_starttag(self, tag, attrs):
        if tag != "input":
            return
        data = dict(attrs)
        self.fields.append((data.get("type"), data.get("name"), len(data.get("value") or "")))


request = urllib.request.Request(
    "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read().decode("utf-8", "replace")
parser = Inputs()
parser.feed(html)
for kind, name, size in parser.fields:
    if name and (name.startswith("__") or "Button" in name or "Statistic" in name):
        print(kind, name, size, flush=True)
print("inputs", len(parser.fields), flush=True)
