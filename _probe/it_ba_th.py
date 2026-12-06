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
PAGES = {
    "it_fam.html": "https://www.istat.it/statistiche-per-temi/popolazione/condizioni-economiche-delle-famiglie/",
    "ba_cal.html": "https://bhas.gov.ba/Calendar/Category/38?lang=en",
}


def fetch(name, url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=25) as response:
        raw = response.read()
        code = response.status
    (OUT / name).write_bytes(raw)
    print(name, code, len(raw), flush=True)
    return raw.decode("utf-8", "replace")


def links(html, needles):
    found = []
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", text)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if any(needle in blob for needle in needles):
            found.append(f"{plain[:90]} | {href[:180]}")
    return found


def main():
    it = fetch("it_fam.html", PAGES["it_fam.html"])
    print("--- IT ---", flush=True)
    for line in links(it, ("spes", "consum", "bilanc", "excel", ".xls", ".pdf", "databrowser", "famigl"))[:80]:
        print(line, flush=True)
    try:
        ba = fetch("ba_cal.html", PAGES["ba_cal.html"])
        print("--- BA ---", flush=True)
        for line in links(ba, ("household", "consumption", "expenditure", "potro", "xls", "pdf", "anket"))[:40]:
            print(line, flush=True)
    except Exception as exc:
        print("ba", type(exc).__name__, flush=True)


if __name__ == "__main__":
    main()
