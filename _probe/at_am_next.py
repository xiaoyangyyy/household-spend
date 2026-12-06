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


def show(html, needles):
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if href in seen:
            continue
        if any(n in blob for n in needles):
            seen.add(href)
            print(plain[:90], "|", href[:190], flush=True)


def main():
    at = fetch(
        "at_hbs.html",
        "https://www.statistik.at/statistiken/bevoelkerung-und-soziales/ausgaben-und-ausstattung-privater-haushalte",
    )
    print("--- AT ---", flush=True)
    show(at, ("konsum", "haushalt", "xlsx", ".xls", "pdf", "ausgaben", "statcube", "ods"))
    try:
        am = fetch("am_px.html", "https://statbank.armstat.am/pxweb/hy/ArmStatBank/")
        print("--- AM ---", flush=True)
        show(am, ("ծախս", "սպառ", "տնտես", "household", "consum", "px"))
    except Exception as exc:
        print("am", type(exc).__name__, flush=True)


if __name__ == "__main__":
    main()
