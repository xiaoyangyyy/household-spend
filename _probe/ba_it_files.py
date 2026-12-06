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
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
        code = response.status
        ctype = response.headers.get("Content-Type", "")
    (OUT / name).write_bytes(raw)
    print(name, code, len(raw), ctype[:80], raw[:4], flush=True)


def main():
    fetch(
        "ba_cis02.xls",
        "https://bhas.gov.ba/data/Publikacije/VremenskeSerije/CIS_02.xls",
    )
    html = None
    req = urllib.request.Request(
        "https://www.istat.it/informazioni-sulla-rilevazione/spese/",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with OPENER.open(req, timeout=30) as response:
        html = response.read()
    (OUT / "it_spese.html").write_bytes(html)
    text = html.decode("utf-8", "replace")
    print("it_spese", len(html), flush=True)
    for href, label in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', text, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", label)
        plain = re.sub(r"\s+", " ", plain).strip()
        blob = (href + " " + plain).casefold()
        if any(n in blob for n in (".xls", ".pdf", "esploradati", "spes", "tavol", "excel", "dati")):
            if "microdat" in blob:
                continue
            print(plain[:100], "|", href[:200], flush=True)


if __name__ == "__main__":
    main()
