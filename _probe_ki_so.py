# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
KEYS = (
    "household", "hies", "hbs", "expenditure", "budget", "consumption", "living",
    "survey", "poverty", "income", "pdf", "hies", "income and expenditure",
)


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


def fetch(url, accept=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if accept:
        headers["Accept"] = accept
    request = urllib.request.Request(url, headers=headers)
    with OPENER.open(request, timeout=25) as response:
        body = response.read(400000)
        return response.status, response.geturl(), body.decode("utf-8", "replace")


print("KIRIBATI", flush=True)
try:
    status, final, html = fetch("https://nso.gov.ki/census-surveys/")
    print(" ", status, final, len(html), flush=True)
    shown = 0
    for href, raw in HREF.findall(html):
        label = clean(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in KEYS) or ".pdf" in href.lower():
            print(" ", href[:180], "|", label[:110], flush=True)
            shown += 1
            if shown >= 30:
                break
    if shown == 0:
        print("  no keyword links", flush=True)
except Exception as error:
    print(" ", type(error).__name__, str(error)[:180], flush=True)

print("SOMALIA NAV", flush=True)
try:
    status, final, html = fetch("https://nbs.gov.so/")
    print(" ", status, len(html), flush=True)
    shown = 0
    for href, raw in HREF.findall(html):
        label = clean(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in ("survey", "household", "expenditure", "hies", "publication", "report", "poverty", "consumption")):
            print(" ", href[:180], "|", label[:100], flush=True)
            shown += 1
            if shown >= 20:
                break
except Exception as error:
    print(" ", type(error).__name__, str(error)[:180], flush=True)

print("RMI", flush=True)
try:
    status, final, html = fetch("https://www.rmieppso.org/", "text/html,application/xhtml+xml")
    print(" ", status, final, len(html), flush=True)
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    print(" TITLE", clean(title.group(1))[:120] if title else "", flush=True)
except Exception as error:
    print(" ", type(error).__name__, str(error)[:180], flush=True)
