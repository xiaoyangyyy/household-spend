# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OUT = Path(r"D:\555\household-spend\_probe")
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(name, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=30) as response:
        raw = response.read()
        print(name, response.status, len(raw), response.geturl(), flush=True)
    (OUT / name).write_bytes(raw)
    return raw.decode("utf-8", "replace")


def show(html):
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        if not plain or href in seen:
            continue
        seen.add(href)
        print(plain[:100], "|", href[:180], flush=True)


def main():
    html = fetch("kz_life.html", "https://stat.gov.kz/industries/labor-and-income/stat-life/")
    print("--- KZ ---", flush=True)
    show(html)
    try:
        raw = fetch("am_api2.txt", "https://statbank.armstat.am/pxweb/api/v1/hy/ArmStatBank")
        print(raw[:500], flush=True)
    except Exception as exc:
        print("am", type(exc).__name__, flush=True)


if __name__ == "__main__":
    main()
