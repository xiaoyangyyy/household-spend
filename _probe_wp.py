# -*- coding: utf-8 -*-
import json
import ssl
import urllib.parse
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=30) as response:
        return response.status, response.read(500000)


def search(base, query):
    url = base + "?" + urllib.parse.urlencode({"search": query, "per_page": 10, "_fields": "link,title"})
    try:
        status, body = get(url)
    except Exception as exc:
        print(type(exc).__name__, base, query, flush=True)
        return
    text = body.decode("utf-8", "replace")
    print("SEARCH", status, query, base, len(body), flush=True)
    try:
        rows = json.loads(text)
    except json.JSONDecodeError:
        print(text[:300], flush=True)
        return
    if not isinstance(rows, list):
        print(str(rows)[:300], flush=True)
        return
    for row in rows:
        title = row.get("title")
        if isinstance(title, dict):
            title = title.get("rendered", "")
        print(" ", title, "=>", row.get("link"), flush=True)


search("https://www.ine.gob.bo/wp-json/wp/v2/pages", "gasto")
search("https://www.ine.gob.bo/wp-json/wp/v2/pages", "presupuesto")
search("https://stats.gov.dm/wp-json/wp/v2/posts", "household")
search("https://stats.gov.dm/wp-json/wp/v2/pages", "survey")
