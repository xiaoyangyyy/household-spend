# -*- coding: utf-8 -*-
import json
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
root = Path(r"D:\555\household-spend\_probe")
queries = (
    "mw_pub_hh.json",
    "https://nsomalawi.mw/wp-json/wp/v2/abp_publication?search=household&per_page=20",
    "mw_pub_exp.json",
    "https://nsomalawi.mw/wp-json/wp/v2/abp_publication?search=expenditure&per_page=20",
    "mw_data_hh.json",
    "https://nsomalawi.mw/wp-json/wp/v2/abp_data?search=household&per_page=20",
    "zm_post_hh.json",
    "https://www.zamstats.gov.zm/wp-json/wp/v2/posts?search=household&per_page=20",
)


def title_of(item):
    rendered = item.get("title", {})
    if isinstance(rendered, dict):
        return rendered.get("rendered", "")
    return str(rendered)


def links_of(item):
    found = []
    blob = json.dumps(item, ensure_ascii=False)
    for url in (
        item.get("link", ""),
        item.get("source_url", ""),
    ):
        if url:
            found.append(url)
    content = item.get("content", {})
    if isinstance(content, dict):
        text = content.get("rendered", "")
    else:
        text = ""
    return found, text


pairs = list(zip(queries[0::2], queries[1::2]))
for name, url in pairs:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=25) as response:
            body = response.read()
            (root / name).write_bytes(body)
            data = json.loads(body)
            print("OK", name, response.status, len(data) if isinstance(data, list) else type(data).__name__, flush=True)
            if isinstance(data, list):
                for item in data[:12]:
                    print(" -", title_of(item)[:140], "|", item.get("link", "")[:160])
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
