# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json,text/plain"})
    with OPENER.open(request, timeout=20) as response:
        raw = response.read(500000)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        return response.status, raw.decode("utf-8", "replace")


status, text = get("https://www.statistique.wf/robots.txt")
print("ROBOTS", status, flush=True)
for line in text.splitlines():
    if "disallow" in line.lower() or line.lower().startswith("user-agent"):
        print(line[:120], flush=True)
print("--- search ---", flush=True)
for query in ("2005", "2006", "ebf"):
    url = "https://www.statistique.wf/wp-json/wp/v2/media?search=" + query + "&per_page=20"
    try:
        status, body = get(url)
    except Exception as error:
        print(query, type(error).__name__, str(error)[:120], flush=True)
        continue
    print("QUERY", query, status, len(body), flush=True)
    try:
        items = json.loads(body)
    except json.JSONDecodeError:
        print(body[:200], flush=True)
        continue
    if isinstance(items, dict):
        print(str(items)[:200], flush=True)
        continue
    for item in items:
        print(" ", item.get("source_url", "")[:160], "|", item.get("title", {}).get("rendered", "")[:80], flush=True)
