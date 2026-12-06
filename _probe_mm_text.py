# -*- coding: utf-8 -*-
import re
import ssl
import urllib.parse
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


request = urllib.request.Request(
    "https://www.csostat.gov.mm/InformationAndReport/SurveyReport",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=40) as response:
    html = response.read(800000).decode("utf-8", "replace")
parser = Links()
parser.feed(html)
print("hrefs", len(parser.hrefs), flush=True)
seen = []
for href in parser.hrefs:
    if href not in seen:
        seen.append(href)
for href in seen:
    print(href[:200], flush=True)
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
print("LINES", len(lines), flush=True)
for line in lines:
    if any(key in line.lower() for key in ("household", "expend", "income", "survey", "hies", "living", "mlcs")):
        print(line[:200], flush=True)

path = "/Menu_principal/Pubica%C3%A7%C3%B5es/relatorios.html"
url = "https://www.stat-guinebissau.com" + path
print("GB", url, flush=True)
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with OPENER.open(request, timeout=30) as response:
        body = response.read(200000).decode("utf-8", "replace")
        print(response.status, response.geturl(), len(body), flush=True)
except Exception as exc:
    print(type(exc).__name__, flush=True)
    body = ""
if body:
    parser = Links()
    parser.feed(body)
    for href in parser.hrefs:
        low = href.lower()
        if any(key in low for key in ("pdf", "xls", "inquer", "despesa", "consumo", "ilap", "ehcvm", "pobre")):
            print(" ", href[:200], flush=True)
