# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        body = response.read(400000)
        return response.status, response.geturl(), body.decode("utf-8", "replace")


print("FAROE WORDS", flush=True)
status, final, html = fetch("https://hagstova.fo/fo")
words = ("nýtsla", "nytsla", "útreið", "utreid", "húsarhald", "husarhald", "brúk", "bruk", "forbr", "privat")
for href, raw in HREF.findall(html):
    label = clean(raw)
    blob = (href + " " + label).lower()
    if any(word in blob for word in words):
        print(" ", href[:160], "|", label[:100], flush=True)

print("STATBANK", flush=True)
try:
    status, final, html = fetch("https://statbank.hagstova.fo/pxweb/fo/H2/")
    print(" ", status, final, len(html), flush=True)
    shown = 0
    for href, raw in HREF.findall(html):
        label = clean(raw)
        if label:
            print(" ", href[:160], "|", label[:100], flush=True)
            shown += 1
            if shown >= 30:
                break
except Exception as error:
    print(" ", type(error).__name__, str(error)[:180], flush=True)

print("FSM POVERTY", flush=True)
try:
    status, final, html = fetch("https://stats.gov.fm/topics/social/poverty-and-hardship/")
    print(" ", status, final, len(html), flush=True)
    for href, raw in HREF.findall(html):
        label = clean(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in ("pdf", "xls", "poverty", "household", "expenditure", "consumption", "hies", "survey")):
            print(" ", href[:180], "|", label[:100], flush=True)
except Exception as error:
    print(" ", type(error).__name__, str(error)[:180], flush=True)
