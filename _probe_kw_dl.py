# -*- coding: utf-8 -*-
import ssl
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPSHandler(context=CTX),
    urllib.request.HTTPCookieProcessor(),
)
PAGE = "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1"
ACTION = "https://www.csb.gov.kw/Pages/Statistics?ID=16&ParentCatID=1"
TARGET = "ctl00$MainContent$RPT_Statistic$ctl01$LinkButton4"
DEST = Path(r"D:\555\household-spend\_probe\kw_hies_2019.bin")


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


request = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    html = response.read().decode("utf-8", "replace")
parser = Inputs()
parser.feed(html)
parser.fields["__EVENTTARGET"] = TARGET
parser.fields["__EVENTARGUMENT"] = ""
data = urllib.parse.urlencode(parser.fields).encode("utf-8")
post = urllib.request.Request(
    ACTION,
    data=data,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": PAGE,
    },
)
with OPENER.open(post, timeout=90) as response:
    body = response.read()
    print("status", response.status, flush=True)
    print("type", response.headers.get("Content-Type"), flush=True)
    print("disp", response.headers.get("Content-Disposition"), flush=True)
    print("bytes", len(body), "head", body[:12], flush=True)
    DEST.write_bytes(body)
if body[:1] == b"<" or body[:5] == b"\r\n<!D":
    text = body.decode("utf-8", "replace")
    for needle in ("خطأ", "error", "Exception", "تحميل", "pdf"):
        print(needle, text.lower().count(needle.lower()), flush=True)
