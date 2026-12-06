# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.gub.uy/instituto-nacional-estadistica/datos-y-estadisticas/encuestas"
OUT = Path(r"D:\555\household-spend\_probe\uy_surveys.html")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=20) as response:
        raw = response.read()
        print(response.status, len(raw), response.geturl(), flush=True)
    OUT.write_bytes(raw)
    html = raw.decode("utf-8", "replace")
    seen = set()
    for href, body in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain).strip()
        key = plain.casefold()
        if not plain or key in seen:
            continue
        if any(n in key for n in ("gasto", "hogar", "ingreso", "consumo", "presupuesto", "egih")):
            seen.add(key)
            print(f"{plain[:100]} | {href[:180]}")


if __name__ == "__main__":
    main()
