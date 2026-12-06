# -*- coding: utf-8 -*-
import base64
import re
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
        self.fields = {}

    def handle_starttag(self, tag, attrs):
        if tag != "input":
            return
        data = dict(attrs)
        name = data.get("name")
        if name:
            self.fields[name] = data.get("value") or ""


request = urllib.request.Request(
    "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read().decode("utf-8", "replace")
parser = Inputs()
parser.feed(html)
raw = parser.fields.get("__VIEWSTATE", "")
pad = "=" * ((4 - len(raw) % 4) % 4)
try:
    blob = base64.b64decode(raw + pad)
except Exception as exc:
    print(type(exc).__name__, flush=True)
    blob = raw.encode("utf-8", "replace")
print("viewstate", len(raw), "decoded", len(blob), flush=True)
text = blob.decode("latin1", "replace")
for match in re.findall(r"[\w./\\\-]{0,40}(?:pdf|xls|xlsx)", text, flags=re.I):
    print(match, flush=True)
for match in re.findall(r"[\x20-\x7e]{6,80}", text):
    if any(key in match.lower() for key in ("income", "expend", "hies", "survey", "2019", "2021", "pdf", "xls")):
        print("ascii", match, flush=True)
