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
        final = response.geturl()
        print(name, response.status, len(raw), final, flush=True)
    (OUT / name).write_bytes(raw)
    return raw.decode("utf-8", "replace")


def main():
    html = fetch("am_pub.html", "https://www.armstat.am/am/?nid=82")
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", text)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if any(n in blob for n in ("տնտես", "սպառ", "ծախս", "կենսամ", "household", "living", "consum")):
            print(plain[:90], "|", href[:160], flush=True)


if __name__ == "__main__":
    main()
