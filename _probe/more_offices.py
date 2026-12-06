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
    "kz_sheets.html": "https://stat.gov.kz/industries/labor-and-income/stat-life/spreadsheets/",
    "sk_home.html": "https://slovak.statistics.sk/",
    "lt_home.html": "https://osp.stat.gov.lt/en/pradzia",
    "cy_home.html": "https://www.cystat.gov.cy/en/default",
    "ua_home.html": "https://www.ukrstat.gov.ua/",
}


def links(html):
    found = []
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        if href in seen:
            continue
        blob = (href + " " + plain).casefold()
        if any(n in blob for n in ("шығыс", "үй шар", "expenditure", "household", "budget", "spotreb", "výdav", "išlaid", "νοικοκυρ", "витрат", "xlsx", "xls")):
            seen.add(href)
            found.append(f"{plain[:90]} | {href[:170]}")
    return found


def main():
    for name, url in PAGES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with OPENER.open(req, timeout=25) as response:
                raw = response.read()
                print(name, response.status, len(raw), response.geturl(), flush=True)
            (OUT / name).write_bytes(raw)
            text = raw.decode("utf-8", "replace")
            for line in links(text)[:20]:
                print(" ", line, flush=True)
        except Exception as exc:
            print(name, type(exc).__name__, flush=True)


if __name__ == "__main__":
    main()
