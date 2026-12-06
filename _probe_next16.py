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
    "survey", "despesa", "despesas", "orcamento", "orçamento", "menage", "gasto",
    "inquerito", "inquérito",
)
URLS = [
    "https://ine.cv/",
    "https://www.nbs.gov.sc/",
    "https://www.palaugov.pw/",
    "https://www.gov.ai/",
    "https://www.gov.ms/",
    "https://icasees.org/",
]


def clean(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=18) as response:
            body = response.read(220000)
            print(" ", response.status, response.geturl(), len(body), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    print(" TITLE", clean(title.group(1))[:120] if title else "", flush=True)
    shown = 0
    for href, raw in HREF.findall(text):
        label = clean(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in KEYS):
            print("  ", href[:160], "|", label[:90], flush=True)
            shown += 1
            if shown >= 10:
                break
    if shown == 0:
        print("  no keyword links", flush=True)
